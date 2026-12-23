// scanner.js (fixed + cleaned for Node 12)
// - uses extractAddressesFromVout() correctly
// - scans matured blocks only (tip - confirmations + 1)
// - persists deposits on all status changes
// - ADVANCED FIX: supports MULTIPLE deposits to the SAME address by tracking processed outpoints (txid:vout)
// - Dec 2026: size-based confirmations, a daily auto-mint limit, manual approval for large
//   deposits, and a reorg guard that pauses the bridge (see bridge-limits.json / approve.js)
// - Dec 8 2026: fully automatic safeguards, no manual approval needed:
//   * every deposit size has a confirmation tier (big deposits just wait longer)
//   * confirmations must also carry real proof-of-work: blocks made easy by stall protection
//     count only for the work they contain, so a miner who withholds hashrate can't
//     confirm a deposit with cheap blocks
//   * a rolling 24h mint cap; extra deposits queue in order and mint when there's room
//   * any reorg of 3+ blocks starts a cooldown with no minting; a reorg that removes an
//     already-minted deposit pauses the bridge, which resumes on its own after a day
// - Dec 20 2026: several deposits paid by ONE XCL transaction now all mint (audit finding 8). The bridge
//   refuses a second mint with the same id, so the first deposit output of a transaction keeps the plain
//   txid (as every earlier mint did) and each further output gets
//   keccak256("xcl-bridge-output", txid, vout). burnScanner.js maps these ids back to the XCL tx.
// - Dec 20 2026: optional BridgeController (MINT_CONTROLLER in .env). When set, mints go through
//   the controller, which enforces on-chain per-mint and per-day limits and a guardian pause.
//   The scanner reads those limits first and holds deposits instead of sending doomed txs.

require("dotenv").config();
const fs = require("fs");
const path = require("path");
const { ethers } = require("ethers");
const logger = require("./logger");
const { makeClient } = require("./xclRpc");
const { loadDeposits, saveDeposits, loadState, saveState } = require("./db");
const { satsToMintWei, toBytes32Txid } = require("./utils");
const bridgeAbi = require("./bridgeAbi.json");

// Auto-gas: after minting wXCL, ask the faucet to send a one-time bit of CHAOS for gas
// to wallets that have none. Fire-and-forget; a failure never affects minting.
const GAS_DRIP_URL = process.env.GAS_DRIP_URL || "https://faucet.chaossnail.com/api/gas-drip";
function requestGasDrip(evmTo) {
  if (!GAS_DRIP_URL || GAS_DRIP_URL === "off") return;
  try {
    const body = JSON.stringify({ address: evmTo });
    const u = new URL(GAS_DRIP_URL);
    const req = require(u.protocol === "http:" ? "http" : "https").request(
      { hostname: u.hostname, port: u.port || undefined, path: u.pathname, method: "POST",
        headers: { "content-type": "application/json", "content-length": Buffer.byteLength(body) }, timeout: 20000 },
      (res) => {
        let data = "";
        res.on("data", (c) => (data += c));
        res.on("end", () => logger.info({ evmTo, status: res.statusCode, resp: data.slice(0, 200) }, "Gas drip"));
      }
    );
    req.on("timeout", () => req.destroy(new Error("timeout")));
    req.on("error", (e) => logger.warn({ evmTo, err: e.message }, "Gas drip request failed"));
    req.end(body);
  } catch (e) {
    logger.warn({ evmTo, err: e && e.message }, "Gas drip error");
  }
}

const POLL_MS = parseInt(process.env.POLL_INTERVAL_MS || "5000", 10);
const CONFIRMATIONS = parseInt(process.env.XCL_CONFIRMATIONS || "6", 10);
const START_HEIGHT = parseInt(process.env.XCL_START_HEIGHT || "0", 10);

const SIDECHAIN_RPC_URL = process.env.SIDECHAIN_RPC_URL;
const CHAIN_ID = parseInt(process.env.CHAIN_ID || "0", 10);
const BRIDGE_CONTRACT = process.env.BRIDGE_CONTRACT;
const RELAYER_PRIVATE_KEY = process.env.RELAYER_PRIVATE_KEY;
const MINT_CONTROLLER = (process.env.MINT_CONTROLLER || "").trim();
const controllerAbi = [
  "function mintFromXCL(bytes32 xclTxid, address to, uint256 amountWei)",
  "function paused() view returns (bool)",
  "function maxPerMint() view returns (uint256)",
  "function remainingToday() view returns (uint256)",
  "function minter() view returns (address)",
];

if (!SIDECHAIN_RPC_URL || !BRIDGE_CONTRACT || !RELAYER_PRIVATE_KEY) {
  throw new Error("Missing SIDECHAIN_RPC_URL / BRIDGE_CONTRACT / RELAYER_PRIVATE_KEY in env");
}

// ---- limits (bridge-limits.json overrides these defaults) ----
const LIMITS_FILE = path.join(__dirname, "bridge-limits.json");
const APPROVALS_FILE = path.join(__dirname, "approvals.json");
const PAUSE_FILE = path.join(__dirname, "PAUSED");
const COIN = 100000000n;
const DEFAULT_LIMITS = {
  // Deposits up to `upTo` XCL need `confirmations`. upTo null = any size.
  tiers: [
    { upTo: 100, confirmations: 10 },
    { upTo: 1000, confirmations: 60 },
    { upTo: 5000, confirmations: 240 },
    { upTo: null, confirmations: 1440 },
  ],
  dailyAutoMintXcl: 2000,      // rolling 24 hours; extra deposits queue until there's room
  reorgWatchBlocks: 1440,      // keep checking recent minted deposits for reorgs this far back
  workRefBlocks: 90,           // "normal" block work = median difficulty of this many blocks before the deposit
  fallbackConfMultiplier: 3,   // if work stays low (hashrate left), a deposit still mints after
  fallbackMinHours: 24,        //   3x the confirmations AND 24 hours, so nothing waits forever
  reorgCooldownDepth: 3,       // a reorg this deep or deeper...
  reorgCooldownHours: 6,       //   ...stops minting for this long
  autoResumeHours: 24,         // a reorg pause (not a manual one) lifts itself after this long
};
function readJson(file, dflt) {
  try { return JSON.parse(fs.readFileSync(file, "utf8")); } catch (e) { return dflt; }
}
function limits() {
  return Object.assign({}, DEFAULT_LIMITS, readJson(LIMITS_FILE, {}));
}
function requiredConfs(sats) {
  const L = limits();
  for (const t of L.tiers) {
    if (t.upTo == null || sats <= BigInt(Math.round(t.upTo)) * COIN) return Math.max(CONFIRMATIONS, t.confirmations);
  }
  return Infinity; // only if bridge-limits.json has no open-ended tier
}
function isPaused() {
  if (!fs.existsSync(PAUSE_FILE)) return false;
  // Reorg pauses lift themselves; a manual pause (approve.js --pause) stays until --unpause.
  try {
    const txt = fs.readFileSync(PAUSE_FILE, "utf8");
    const hrs = Number(limits().autoResumeHours) || 0;
    // The pause time is the timestamp written at the start of the file; the file time is a fallback.
    const stamped = Date.parse((txt.trim().split(/\s+/)[0]) || "");
    const age = Date.now() - (isNaN(stamped) ? fs.statSync(PAUSE_FILE).mtimeMs : stamped);
    if (hrs > 0 && !/by hand/.test(txt) && age > hrs * 3600 * 1000) {
      fs.unlinkSync(PAUSE_FILE);
      logger.warn({ was: txt.trim() }, "Bridge auto-resumed after reorg pause");
      return false;
    }
  } catch (e) { /* fall through: stay paused */ }
  return true;
}
function pauseBridge(reason) {
  if (!isPaused()) fs.writeFileSync(PAUSE_FILE, new Date(Date.now()).toISOString() + " " + reason + "\n");
  logger.error({ reason }, "BRIDGE PAUSED");
}
function isApproved(opKey) {
  const a = readJson(APPROVALS_FILE, { approved: [] });
  return Array.isArray(a.approved) && a.approved.indexOf(opKey) !== -1;
}
// ---- chain view: recent block hashes + difficulty, to spot reorgs and weigh confirmations by work ----
async function updateChainView(rpc, state, tip) {
  const L = limits();
  const keep = Math.max(Number(L.reorgWatchBlocks) || 0, 1440) + (Number(L.workRefBlocks) || 90) + 10;
  const lo = Math.max(0, tip - keep);
  const chain = state.chain = state.chain || {};
  let forkLow = null;
  const oldTip = Object.keys(chain).reduce((m, k) => Math.max(m, Number(k)), -1);
  for (let h = oldTip; h > tip; h--) { if (chain[h]) { forkLow = h; delete chain[h]; } } // chain got shorter
  for (let h = tip; h >= lo; h--) {
    const hash = await rpc.call("getblockhash", [h]);
    if (chain[h] && chain[h][0] === hash) break; // everything below matches too
    if (chain[h]) forkLow = h;
    const hd = await rpc.call("getblockheader", [hash]);
    chain[h] = [hash, Number(hd.difficulty), Number(hd.time)];
  }
  for (const k of Object.keys(chain)) if (Number(k) < lo) delete chain[k];

  if (forkLow != null) {
    const depth = Math.max(oldTip, tip) - forkLow + 1;
    logger.warn({ forkLow, depth, tip }, "Chain reorganization seen");
    // Rescan from the fork; held deposits above it are dropped and re-found if they were re-mined.
    if (state.lastHeight != null && state.lastHeight > forkLow) state.lastHeight = forkLow;
    for (const k of Object.keys(state.pending || {})) {
      if (state.pending[k].height >= forkLow) delete state.pending[k];
    }
    if (depth >= (Number(L.reorgCooldownDepth) || 3)) {
      state.cooldownUntil = Date.now() + (Number(L.reorgCooldownHours) || 6) * 3600 * 1000;
      state.cooldownReason = "reorg of " + depth + " blocks at height " + forkLow;
      logger.error({ until: new Date(state.cooldownUntil).toISOString(), depth }, "Reorg cooldown: minting stopped");
    }
  }
}

// Confirmations weighted by proof-of-work: total difficulty since the deposit divided by the
// median difficulty of the blocks just before it. Cheap stall-protection blocks add little.
function workConfs(state, d, tip) {
  const chain = state.chain || {};
  const n = Number(limits().workRefBlocks) || 90;
  const ref = [];
  for (let h = d.height - n; h < d.height; h++) if (chain[h]) ref.push(chain[h][1]);
  if (ref.length < Math.min(10, n) || !chain[d.height]) return null; // not enough history: count blocks only
  ref.sort((a, b) => a - b);
  const median = ref[Math.floor(ref.length / 2)];
  if (!(median > 0)) return null;
  let sum = 0;
  for (let h = d.height; h <= tip; h++) if (chain[h]) sum += chain[h][1];
  return Math.floor(sum / median + 1e-9);
}

function autoMintedLast24h(state) {
  const cutoff = Date.now() - 24 * 3600 * 1000;
  state.mintLog = (state.mintLog || []).filter((m) => m.t >= cutoff);
  return state.mintLog.filter((m) => m.auto).reduce((a, m) => a + BigInt(m.sats), 0n);
}

const provider = new ethers.providers.JsonRpcProvider(
  SIDECHAIN_RPC_URL,
  CHAIN_ID || undefined
);
const signer = new ethers.Wallet(RELAYER_PRIVATE_KEY, provider);
const bridge = new ethers.Contract(BRIDGE_CONTRACT, bridgeAbi, signer);
const controller = MINT_CONTROLLER ? new ethers.Contract(MINT_CONTROLLER, controllerAbi, signer) : null;
const minterContract = controller || bridge;

// With a controller, check its on-chain limits before minting. Returns null when the mint
// fits, otherwise a hold reason. A read error returns null and lets the mint try normally.
async function controllerHold(mintWei) {
  if (!controller) return null;
  try {
    if (await controller.paused()) return "controller_paused";
    if (mintWei.gt(await controller.maxPerMint())) return "controller_over_max";
    if (mintWei.gt(await controller.remainingToday())) return "controller_daily_limit";
  } catch (e) {
    logger.warn({ err: (e && e.message) || String(e) }, "Could not read controller limits");
  }
  return null;
}

function sleep(ms) {
  return new Promise((r) => setTimeout(r, ms));
}

function amountToSats(voutValue) {
  // voutValue comes as decimal XCL from the node (e.g. 5, 28.267414). Convert to integer sats
  // without floating-point error. JavaScript prints values under 0.000001 in exponent form
  // ("9.9e-7"), which the plain split would turn into an invalid BigInt and crash the scanner
  // on any block holding an output under 100 sats. Exponent-form and any
  // other odd values go through toFixed(8), which is exact at that size. Returns -1n when the
  // value can't be read, so the caller skips that output instead of crashing.
  let s = typeof voutValue === "string" ? voutValue.trim() : String(voutValue);
  if (/e/i.test(s)) {
    const n = Number(s);
    if (!Number.isFinite(n) || n < 0) return -1n;
    s = n.toFixed(8);
  }
  const m = /^(\d+)(?:\.(\d+))?$/.exec(s);
  if (!m) return -1n;
  const frac = ((m[2] || "") + "00000000").slice(0, 8);
  return BigInt(m[1]) * 100000000n + BigInt(frac);
}

function extractAddressesFromVout(vout) {
  const spk = (vout && vout.scriptPubKey) || {};
  const out = [];

  // Some forks return a single string
  if (typeof spk.address === "string" && spk.address.length) out.push(spk.address);

  // Many return an array
  if (Array.isArray(spk.addresses) && spk.addresses.length) {
    for (const a of spk.addresses) out.push(a);
  }

  // De-dupe
  const uniq = {};
  for (const a of out) uniq[a] = true;
  return Object.keys(uniq);
}

function computeConfs(tip, h, tx) {
  // Prefer tx.confirmations if present
  if (typeof tx.confirmations === "number") return tx.confirmations;

  // Some forks include tx.height
  const txHeight = (typeof tx.height === "number") ? tx.height : h;
  return (tip - txHeight + 1);
}

function outpointKey(txid, voutIndex) {
  return txid + ":" + String(voutIndex);
}

// The id the bridge records for this deposit output (see header). Throws if the wallet can't say
// which deposit outputs the transaction has; the mint is then retried later.
function outputId(txid, vout) {
  return ethers.utils.solidityKeccak256(["string", "bytes32", "uint32"], ["xcl-bridge-output", "0x" + txid, vout]);
}
async function mintIdFor(deposits, d) {
  const w = await makeClient().call("gettransaction", [d.txid, true]);
  let first = d.vout;
  for (const det of (w && w.details) || []) {
    if (det.category === "receive" && deposits[det.address] && typeof det.vout === "number" && det.vout < first) first = det.vout;
  }
  return first === d.vout ? toBytes32Txid(d.txid) : outputId(d.txid, d.vout);
}

// Mint one deposit outpoint. Returns true on success.
async function mintDeposit(deposits, state, d, auto) {
  const rec = deposits[d.addr];
  if (!rec) return false;
  if (!rec.processedOutpoints) rec.processedOutpoints = [];
  if (rec.processedOutpoints.indexOf(d.opKey) !== -1) return true;

  const sats = BigInt(d.sats);
  const mintWei = satsToMintWei(sats);
  const evmTo = rec.evmTo;

  logger.info(
    { h: d.height, txid: d.txid, voutIndex: d.vout, addr: d.addr, outpoint: d.opKey, sats: sats.toString(), mintWei: mintWei.toString(), evmTo, auto },
    "Deposit cleared; minting"
  );

  try {
    const gasLimit = ethers.BigNumber.from("500000");
    const txBytes32 = await mintIdFor(deposits, d);

    const mintTx = await minterContract.mintFromXCL(txBytes32, evmTo, mintWei, { gasLimit });
    logger.info({ hash: mintTx.hash, mintId: txBytes32 }, "Mint tx sent");

    const receipt = await mintTx.wait(1);

    logger.info(
      { blockNumber: receipt.blockNumber, txHash: receipt.transactionHash },
      "Mint confirmed"
    );

    // Mark outpoint processed so we can mint again if another deposit hits this same address later
    rec.processedOutpoints.push(d.opKey);

    // Keep latest mint info (for UI/debug)
    rec.status = "minted";
    rec.mintTx = receipt.transactionHash;
    rec.xclTxid = d.txid;
    rec.vout = d.vout;
    rec.amountSats = sats.toString();
    rec.lastMintAt = Math.floor(Date.now() / 1000);
    deposits[d.addr] = rec;

    state.mintLog = state.mintLog || [];
    state.mintLog.push({ t: Date.now(), sats: sats.toString(), auto: !!auto });
    state.minted = state.minted || [];
    state.minted.push({ opKey: d.opKey, height: d.height, blockHash: d.blockHash });
    if (state.minted.length > 2000) state.minted = state.minted.slice(-2000);

    requestGasDrip(evmTo);
    return true;
  } catch (e) {
    rec.status = "mint_error";
    rec.lastError = (e && e.message) ? e.message : String(e);
    deposits[d.addr] = rec;

    logger.error({ err: rec.lastError, txid: d.txid, addr: d.addr, outpoint: d.opKey }, "Mint failed");
    return false;
  }
}

// Decide what to do with a deposit that has at least the base confirmations.
// Returns true if this deposit is waiting only for room under the daily cap.
async function handleDeposit(deposits, state, d, confs, tip, queueBlocked) {
  const rec = deposits[d.addr];
  const sats = BigInt(d.sats);
  const L = limits();
  const need = requiredConfs(sats);
  const approved = isApproved(d.opKey); // optional manual override; never required
  if (!d.firstSeen) d.firstSeen = Date.now();
  const wc = workConfs(state, d, tip);
  const enoughWork = wc == null || wc >= need;
  const ageH = (Date.now() - d.firstSeen) / 3600000;
  const fallback = confs >= need * (Number(L.fallbackConfMultiplier) || 3) && ageH >= (Number(L.fallbackMinHours) || 24);
  const confirmed = need !== Infinity && confs >= need && (enoughWork || fallback);
  const minted24 = autoMintedLast24h(state);
  // A deposit bigger than the whole cap can still mint, but only when nothing else was minted in 24h.
  const withinDaily = minted24 === 0n || minted24 + sats <= BigInt(Math.round(L.dailyAutoMintXcl)) * COIN;
  const cooling = state.cooldownUntil && Date.now() < state.cooldownUntil;

  let go = false, auto = false;
  if (approved) go = true;
  else if (confirmed && withinDaily && !queueBlocked && !cooling) { go = true; auto = true; }

  let ctlHold = null;
  if (go && !isPaused() && !(d.nextTry && Date.now() < d.nextTry)) {
    ctlHold = await controllerHold(ethers.BigNumber.from(satsToMintWei(sats).toString()));
    if (!ctlHold) {
      const ok = await mintDeposit(deposits, state, d, auto);
      if (ok) { delete state.pending[d.opKey]; return; }
      d.nextTry = Date.now() + 60000; // back off a minute after a failed mint
    }
  }

  const reason = isPaused() ? "bridge_paused"
    : ctlHold ? ctlHold
    : approved ? "retrying"
    : need === Infinity ? "no_tier"
    : confs < need ? "waiting_confirmations"
    : !confirmed ? "waiting_work"
    : cooling ? "chain_cooldown"
    : "daily_limit_queue";
  if (!state.pending[d.opKey] || state.pending[d.opKey].reason !== reason) {
    logger.info({ outpoint: d.opKey, sats: d.sats, confs, workConfs: wc, need: need === Infinity ? null : need, reason }, "Deposit held");
  }
  state.pending[d.opKey] = Object.assign({}, d, { reason, need: need === Infinity ? null : need, confs, workConfs: wc, evmTo: rec && rec.evmTo });
  if (rec) {
    rec.status = (reason === "waiting_confirmations" || reason === "waiting_work") ? "seen_unconfirmed" : "held";
    rec.holdReason = reason; deposits[d.addr] = rec;
  }
  // Deposits behind one that is waiting for room keep their order.
  // A deposit over the controller's per-mint max waits for the owner without blocking others.
  return reason === "daily_limit_queue" || reason === "controller_daily_limit";
}

// Re-check held deposits and watch recently minted ones for chain reorganizations.
async function processPending(rpc, deposits, state, tip) {
  state.pending = state.pending || {};
  // Oldest first, and once one deposit is waiting for room under the cap, later ones wait behind it.
  const keys = Object.keys(state.pending).sort((a, b) =>
    (state.pending[a].height - state.pending[b].height) || (a < b ? -1 : 1));
  let queueBlocked = false;
  for (const opKey of keys) {
    const d = state.pending[opKey];
    if (!d) continue;
    let hashNow = null;
    try { hashNow = await rpc.call("getblockhash", [d.height]); } catch (e) { hashNow = null; }
    if (hashNow !== d.blockHash) {
      // Not minted yet, so nothing is lost: drop it and rescan from there. If the transaction
      // was re-mined in the new chain it is found again and starts confirming from scratch.
      logger.warn({ outpoint: opKey, height: d.height }, "Held deposit's block left the chain; rescanning");
      delete state.pending[opKey];
      if (state.lastHeight != null && state.lastHeight > d.height) state.lastHeight = d.height;
      continue;
    }
    if (await handleDeposit(deposits, state, d, tip - d.height + 1, tip, queueBlocked)) queueBlocked = true;
  }

  const watch = limits().reorgWatchBlocks;
  for (const m of (state.minted || [])) {
    if (!m.blockHash || tip - m.height > watch) continue;
    let hashNow = null;
    try { hashNow = await rpc.call("getblockhash", [m.height]); } catch (e) { hashNow = null; }
    if (hashNow && hashNow !== m.blockHash) {
      pauseBridge("reorg: minted deposit " + m.opKey + " at height " + m.height + " is no longer in the chain");
      m.blockHash = null; // report once
    }
  }
}

async function scanOnce() {
  const rpc = makeClient();
  const deposits = loadDeposits();
  const state = loadState();
  state.pending = state.pending || {};

  const tip = await rpc.call("getblockcount");

  await updateChainView(rpc, state, tip);
  isPaused(); // lets an expired reorg pause lift itself even when nothing is waiting
  await processPending(rpc, deposits, state, tip);
  saveDeposits(deposits);
  saveState(state);

  // Only scan blocks that can possibly be >= CONFIRMATIONS
  // If tip=100 and CONF=6, last "matured" block is 95
  const maturedTip = tip - Math.max(0, CONFIRMATIONS - 1);

  const lastHeight = (state.lastHeight == null) ? START_HEIGHT : state.lastHeight;
  const fromH = Math.max(0, lastHeight);

  // Nothing matured yet
  if (maturedTip < fromH) {
    logger.debug({ tip, maturedTip, fromH }, "No matured blocks to scan yet");
    return;
  }

  logger.info(`Scanning matured heights ${fromH} -> ${maturedTip}`);

  for (let h = fromH; h <= maturedTip; h++) {
    const blockHash = await rpc.call("getblockhash", [h]);
    const block = await rpc.call("getblock", [blockHash, 2]); // verbose=2 includes decoded tx

    for (const tx of block.tx || []) {
      const txid = tx.txid;

      for (let voutIndex = 0; voutIndex < (tx.vout || []).length; voutIndex++) {
        const vout = tx.vout[voutIndex];
        const addrs = extractAddressesFromVout(vout);
        if (!addrs.length) continue;

        const sats = amountToSats(vout.value);
        if (sats < 0n) {
          logger.warn({ txid, vout: voutIndex, value: String(vout.value) }, "Skipping output with an unreadable amount");
          continue;
        }
        if (sats === 0n) continue;

        for (const addr of addrs) {
          const rec = deposits[addr];
          if (!rec) continue;

          const effectiveConfs = computeConfs(tip, h, tx);
          const opKey = outpointKey(txid, voutIndex);

          // Initialize processed outpoints list (backward compatible)
          if (!rec.processedOutpoints) rec.processedOutpoints = [];
          if (!Array.isArray(rec.processedOutpoints)) rec.processedOutpoints = [];

          // Always update last-seen fields (even if already processed)
          rec.lastSeenHeight = h;
          rec.lastSeenTxid = txid;
          rec.lastSeenVout = voutIndex;
          rec.lastSeenSats = sats.toString();
          rec.confirmations = effectiveConfs;
          deposits[addr] = rec;

          // If we've already processed this exact outpoint, skip minting it again
          if (rec.processedOutpoints.indexOf(opKey) !== -1) continue;
          if (state.pending[opKey]) continue; // already held; processPending handles it

          state.pending[opKey] = { opKey, addr, txid, vout: voutIndex, sats: sats.toString(), height: h, blockHash,
            firstSeen: Date.now(), reason: "new", confs: effectiveConfs, evmTo: rec.evmTo };
          logger.info({ outpoint: opKey, sats: sats.toString(), height: h }, "Deposit found");
        }
      }
    }

    // Persist deposits + state after each height
    saveDeposits(deposits);
    state.lastHeight = h + 1;
    saveState(state);
  }

  await processPending(rpc, deposits, state, tip);
  saveDeposits(deposits);
  saveState(state);
}

async function main() {
  const evmAddr = await signer.getAddress();
  logger.info({ evmAddr }, "Relayer EVM address");
  logger.info({ CONFIRMATIONS, START_HEIGHT, POLL_MS, limits: limits() }, "Scanner config");

  const chainId = await provider.getNetwork().then((n) => n.chainId);
  logger.info({ chainId, rpc: SIDECHAIN_RPC_URL, bridge: BRIDGE_CONTRACT, controller: MINT_CONTROLLER || null }, "Chaos Snail EVM connected");
  if (controller) {
    try {
      const m = await controller.minter();
      if (m.toLowerCase() !== evmAddr.toLowerCase()) logger.error({ minter: m, evmAddr }, "Relayer is NOT the controller's minter; mints will fail");
      logger.info({ minter: m, maxPerMint: (await controller.maxPerMint()).toString(), remainingToday: (await controller.remainingToday()).toString() }, "Controller()");
    } catch (e) {
      logger.warn({ err: (e && e.message) || e }, "Could not read controller");
    }
  }

  try {
    const owner = await bridge.owner();
    logger.info({ owner }, "Bridge owner()");
  } catch (e) {
    logger.warn({ err: (e && e.message) ? e.message : e }, "Could not read bridge.owner() (ABI mismatch?)");
  }

  while (true) {
    try {
      await scanOnce();
    } catch (e) {
      logger.error({ err: (e && e.message) ? e.message : e }, "Loop error");
    }
    await sleep(POLL_MS);
  }
}

if (require.main === module) {
  main().catch((e) => {
    logger.error(e, "Fatal");
    process.exit(1);
  });
} else {
  module.exports = { scanOnce, requiredConfs, workConfs, limits, amountToSats }; // for tests
}
