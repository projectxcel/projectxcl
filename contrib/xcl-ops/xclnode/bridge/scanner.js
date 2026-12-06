// scanner.js (fixed + cleaned for Node 12)
// - uses extractAddressesFromVout() correctly
// - scans matured blocks only (tip - confirmations + 1)
// - persists deposits on all status changes
// - ADVANCED FIX: supports MULTIPLE deposits to the SAME address by tracking processed outpoints (txid:vout)
// - Dec 2026: size-based confirmations, a daily auto-mint limit, manual approval for large
//   deposits, and a reorg guard that pauses the bridge (see bridge-limits.json / approve.js)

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

if (!SIDECHAIN_RPC_URL || !BRIDGE_CONTRACT || !RELAYER_PRIVATE_KEY) {
  throw new Error("Missing SIDECHAIN_RPC_URL / BRIDGE_CONTRACT / RELAYER_PRIVATE_KEY in env");
}

// ---- limits (bridge-limits.json overrides these defaults) ----
const LIMITS_FILE = path.join(__dirname, "bridge-limits.json");
const APPROVALS_FILE = path.join(__dirname, "approvals.json");
const PAUSE_FILE = path.join(__dirname, "PAUSED");
const COIN = 100000000n;
const DEFAULT_LIMITS = {
  // Deposits up to `upTo` XCL need `confirmations`. Anything above the last tier needs approval.
  tiers: [{ upTo: 250, confirmations: 6 }, { upTo: 2000, confirmations: 30 }],
  dailyAutoMintXcl: 5000, // rolling 24 hours; beyond this, deposits wait for approval
  reorgWatchBlocks: 300,  // keep checking this many recent minted deposits for reorgs
};
function readJson(file, dflt) {
  try { return JSON.parse(fs.readFileSync(file, "utf8")); } catch (e) { return dflt; }
}
function limits() {
  return Object.assign({}, DEFAULT_LIMITS, readJson(LIMITS_FILE, {}));
}
function requiredConfs(sats) {
  const L = limits();
  for (const t of L.tiers) if (sats <= BigInt(Math.round(t.upTo)) * COIN) return Math.max(CONFIRMATIONS, t.confirmations);
  return Infinity; // needs approval
}
function isPaused() { return fs.existsSync(PAUSE_FILE); }
function pauseBridge(reason) {
  if (!isPaused()) fs.writeFileSync(PAUSE_FILE, new Date().toISOString() + " " + reason + "\n");
  logger.error({ reason }, "BRIDGE PAUSED");
}
function isApproved(opKey) {
  const a = readJson(APPROVALS_FILE, { approved: [] });
  return Array.isArray(a.approved) && a.approved.indexOf(opKey) !== -1;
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

function sleep(ms) {
  return new Promise((r) => setTimeout(r, ms));
}

function amountToSats(voutValue) {
  // voutValue comes as decimal XCL (e.g. 5, 28.267414)
  // Convert safely by string -> integer sats
  // NOTE: assumes <= 8 decimals
  const s = voutValue.toString();
  const parts = s.split(".");
  const whole = parts[0];
  const fracRaw = parts[1] || "";
  const frac = (fracRaw + "00000000").slice(0, 8);
  return BigInt(whole) * 100000000n + BigInt(frac);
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
    const txBytes32 = toBytes32Txid(d.txid);

    const mintTx = await bridge.mintFromXCL(txBytes32, evmTo, mintWei, { gasLimit });
    logger.info({ hash: mintTx.hash }, "Mint tx sent");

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
async function handleDeposit(deposits, state, d, confs) {
  const rec = deposits[d.addr];
  const sats = BigInt(d.sats);
  const need = requiredConfs(sats);
  const approved = isApproved(d.opKey);
  const withinDaily = autoMintedLast24h(state) + sats <= BigInt(Math.round(limits().dailyAutoMintXcl)) * COIN;

  let go = false, auto = false;
  if (approved) go = true;
  else if (need !== Infinity && confs >= need && withinDaily) { go = true; auto = true; }

  if (go && !isPaused() && !(d.nextTry && Date.now() < d.nextTry)) {
    const ok = await mintDeposit(deposits, state, d, auto);
    if (ok) { delete state.pending[d.opKey]; return; }
    d.nextTry = Date.now() + 60000; // back off a minute after a failed mint
  }

  const reason = isPaused() ? "bridge_paused"
    : approved ? "retrying"
    : need === Infinity ? "needs_approval_large"
    : !withinDaily ? "needs_approval_daily_limit"
    : "waiting_confirmations";
  if (!state.pending[d.opKey] || state.pending[d.opKey].reason !== reason) {
    logger.info({ outpoint: d.opKey, sats: d.sats, confs, need: need === Infinity ? "approval" : need, reason }, "Deposit held");
  }
  state.pending[d.opKey] = Object.assign({}, d, { reason, need: need === Infinity ? null : need, confs, evmTo: rec && rec.evmTo });
  if (rec) { rec.status = reason === "waiting_confirmations" ? "seen_unconfirmed" : "held"; rec.holdReason = reason; deposits[d.addr] = rec; }
}

// Re-check held deposits and watch recently minted ones for chain reorganizations.
async function processPending(rpc, deposits, state, tip) {
  state.pending = state.pending || {};
  for (const opKey of Object.keys(state.pending)) {
    const d = state.pending[opKey];
    let hashNow = null;
    try { hashNow = await rpc.call("getblockhash", [d.height]); } catch (e) { hashNow = null; }
    if (hashNow !== d.blockHash) {
      logger.error({ outpoint: opKey, height: d.height }, "Held deposit's block is no longer in the chain; dropped");
      delete state.pending[opKey];
      pauseBridge("reorg: held deposit " + opKey + " at height " + d.height + " disappeared");
      continue;
    }
    await handleDeposit(deposits, state, d, tip - d.height + 1);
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
        if (sats <= 0n) continue;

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

          await handleDeposit(deposits, state,
            { opKey, addr, txid, vout: voutIndex, sats: sats.toString(), height: h, blockHash },
            effectiveConfs);
        }
      }
    }

    // Persist deposits + state after each height
    saveDeposits(deposits);
    state.lastHeight = h + 1;
    saveState(state);
  }
}

async function main() {
  const evmAddr = await signer.getAddress();
  logger.info({ evmAddr }, "Relayer EVM address");
  logger.info({ CONFIRMATIONS, START_HEIGHT, POLL_MS, limits: limits() }, "Scanner config");

  const chainId = await provider.getNetwork().then((n) => n.chainId);
  logger.info({ chainId, rpc: SIDECHAIN_RPC_URL, bridge: BRIDGE_CONTRACT }, "Chaos Snail EVM connected");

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

main().catch((e) => {
  logger.error(e, "Fatal");
  process.exit(1);
});
