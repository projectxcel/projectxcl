// burnScanner.js: releases XCL when wXCL is burned on ChaosSnail (pm2: chaossnail-burn-scanner).
//
// Dec 20 2026, release guards (see BRIDGE-AUDIT in the repo):
//  * Every wXCL mint on chain must trace back to a real XCL deposit into the bridge wallet.
//    A mint that doesn't (for example one made with a stolen relayer key) pauses all releases.
//  * Before each payout: wXCL supply + all unpaid burns must be covered by the XCL reserve.
//  * Rolling 24h release cap; bigger burns queue oldest-first and pay out when there's room.
//  * A burn is paid only after CHAOS_CONFIRMATIONS ChaosSnail blocks.
//  * A payout is marked "sending" before sendtoaddress and tagged with a wallet comment, so a crash
//    can never pay the same burn twice.
//  * Dec 20 2026 (GHSA-2hqf-6rr5-2923): only a definite refusal from the node puts a payout back in
//    the queue. After a timeout or lost reply the payout stays "sending" and is never re-sent blindly:
//    every loop looks for its tagged send in the wallet (paid if found). It is queued again only
//    when the wallet still has no such send SEND_UNCERTAIN_MIN minutes later.
//  * Pauses write RELEASES_PAUSED. Automatic pauses stay until a person checks and runs
//    `node release-tools.js --unpause` (only ever needed after a security alarm).
//  * `node burnScanner.js --audit` checks every past mint and prints the result; it pays nothing.
const path = require("path");
require("dotenv").config({ path: path.join(__dirname, ".env"), override: true });

const axios = require("axios");
const fs = require("fs");
const { ethers } = require("ethers");

const {
  XCL_RPC_URL, XCL_RPC_USER, XCL_RPC_PASS,
  SIDECHAIN_RPC_URL, CHAIN_ID, BRIDGE_CONTRACT,
  BURN_START_BLOCK, BURN_STATE_PATH, BURN_POLL_INTERVAL_MS, MAX_PAYOUT_XCL, DEPOSITS_DB_PATH,
} = process.env;

["XCL_RPC_URL", "XCL_RPC_USER", "XCL_RPC_PASS", "SIDECHAIN_RPC_URL", "CHAIN_ID", "BRIDGE_CONTRACT"].forEach((n) => {
  if (!process.env[n] || String(process.env[n]).trim() === "") throw new Error("Missing required env var: " + n);
});

const AUDIT = process.argv.indexOf("--audit") !== -1;
const pollMs = Number(BURN_POLL_INTERVAL_MS || 5000);
const startBlock = Number(BURN_START_BLOCK || 0);
const WXCL = (process.env.WXCL_ADDRESS || "0xe0Bc89DD2236a8705CDb4D625961c498b0802AF0").toLowerCase();
const BRIDGE = BRIDGE_CONTRACT.toLowerCase();
const DIR = __dirname;
const PAUSE_FILE = path.join(DIR, "RELEASES_PAUSED");
const LIMITS_FILE = path.join(DIR, "release-limits.json");
const LEGACY_FILE = path.join(DIR, "legacy-mints.json");
const DEPOSITS_FILE = DEPOSITS_DB_PATH && DEPOSITS_DB_PATH.trim() ? DEPOSITS_DB_PATH.trim() : path.join(DIR, "deposits.json");
const statePath = BURN_STATE_PATH && BURN_STATE_PATH.trim() ? BURN_STATE_PATH.trim() : "./burn_state.json";

// Hard ceiling per burn (unchanged behaviour): bigger burns are recorded and never paid automatically.
const hardMax = (() => { const n = parseFloat(String(MAX_PAYOUT_XCL || "").trim()); return Number.isFinite(n) && n > 0 ? n : 25; })();

const DEFAULT_LIMITS = {
  dailyReleaseXcl: 10000,   // rolling 24 hours; a single burn bigger than this pays alone when nothing else was released in 24h
  chaosConfirmations: 12,   // ChaosSnail blocks (2 s each) before a burn is paid
  reserveToleranceXcl: 1,   // rounding slack for the reserve check
  xclMinConfirmations: 6,   // a mint's XCL deposit must have at least this many confirmations
  logChunk: 100000,         // ChaosSnail blocks per eth_getLogs request
};
function readJson(f, d) { try { return JSON.parse(fs.readFileSync(f, "utf8")); } catch (e) { return d; } }
function limits() { return Object.assign({}, DEFAULT_LIMITS, readJson(LIMITS_FILE, {})); }

const WEI_PER_SAT = ethers.BigNumber.from("10000000000"); // 1e10
const ZERO = ethers.constants.Zero;
const TRANSFER_TOPIC = ethers.utils.id("Transfer(address,address,uint256)");
const ZERO_TOPIC = ethers.utils.hexZeroPad("0x00", 32);
const MINT_IFACE = new ethers.utils.Interface(["function mintFromXCL(bytes32 xclTxid,address to,uint256 amountWei)"]);
const MINT_SELECTOR = MINT_IFACE.getSighash("mintFromXCL");
const BRIDGE_ABI = ["event Burned(uint256 indexed burnId, address indexed from, string xclAddress, uint256 amount)"];
const TOKEN_ABI = ["function totalSupply() view returns (uint256)"];
// Contracts allowed to call mintFromXCL-style mints. Phase 2 adds the bridge controller here.
const MINT_CALLERS = [BRIDGE].concat(String(process.env.MINT_CALLERS || "").split(",").map((s) => s.trim().toLowerCase()).filter(Boolean));

function log() { console.log.apply(console, [new Date().toISOString()].concat([].slice.call(arguments))); }

function saveStateAtomic(st) {
  const tmp = statePath + ".tmp";
  fs.writeFileSync(tmp, JSON.stringify(st, null, 2));
  fs.renameSync(tmp, statePath);
}
function loadState() {
  const st = readJson(statePath, null) || {};
  if (typeof st.lastScannedBlock !== "number") st.lastScannedBlock = startBlock;
  st.processed = st.processed || {};
  st.mints = st.mints || { lastBlock: startBlock - 1, verifiedWei: "0", legacyWei: "0", count: 0, bad: [] };
  st.releaseLog = st.releaseLog || [];
  return st;
}

async function xclRpc(method, params) {
  try {
    const res = await axios.post(XCL_RPC_URL, { jsonrpc: "1.0", id: "burn-relayer", method, params: params || [] },
      { auth: { username: XCL_RPC_USER, password: XCL_RPC_PASS }, timeout: 30000, headers: { "content-type": "text/plain" } });
    if (res.data && res.data.error) { const e = new Error("XCL RPC error: " + JSON.stringify(res.data.error)); e.definitive = true; throw e; }
    return res.data.result;
  } catch (err) {
    if (err.definitive) throw err;
    const status = err.response ? err.response.status : "NO_HTTP_RESPONSE";
    const body = err.response ? JSON.stringify(err.response.data) : "";
    const e = new Error("XCL_RPC_FAIL method=" + method + " status=" + status + " body=" + body + " msg=" + err.message);
    // The node answered with an RPC error: it refused the call, so nothing was done.
    // Anything else (timeout, connection lost, no reply) leaves the outcome unknown.
    e.definitive = !!(err.response && err.response.data && err.response.data.error);
    throw e;
  }
}

function satsFromXclNumber(x) {
  const s = Number(x).toFixed(8); const p = s.split(".");
  return ethers.BigNumber.from(p[0]).mul(100000000).add(ethers.BigNumber.from(p[1]));
}
function satsToXcl(sats) {
  const s = sats.toString().padStart(9, "0");
  const frac = s.slice(-8).replace(/0+$/, "");
  return (s.slice(0, -8) || "0") + (frac ? "." + frac : "");
}
function weiToSats(wei) { return wei.div(WEI_PER_SAT); }

function isPaused() { return fs.existsSync(PAUSE_FILE); }
function pauseReleases(reason) {
  if (!isPaused()) fs.writeFileSync(PAUSE_FILE, new Date().toISOString() + " " + reason + "\n");
  console.error(new Date().toISOString(), "RELEASES PAUSED:", reason);
}

// ---- ids for further deposit outputs of one XCL transaction (audit finding 8) ----
function outputId(txid, vout) {
  return ethers.utils.solidityKeccak256(["string", "bytes32", "uint32"], ["xcl-bridge-output", "0x" + txid, vout]).toLowerCase();
}
// Index of outputId -> {txid, vout} over every receive in the bridge wallet, built from the wallet's
// own history (listsinceblock), so only real deposits into the wallet can ever resolve.
let outIndex = null, outIndexBlock = "";
async function resolveOutputId(id) {
  if (outIndex && outIndex[id]) return outIndex[id];
  if (!outIndex) outIndex = {};
  const r = await xclRpc("listsinceblock", [outIndexBlock, 1, true]);
  for (const t of r.transactions || []) {
    if (t.category !== "receive" || typeof t.vout !== "number") continue;
    outIndex[outputId(t.txid, t.vout)] = { txid: t.txid, vout: t.vout };
  }
  outIndexBlock = r.lastblock || outIndexBlock;
  return outIndex[id] || null;
}

// ---- mint provenance: every wXCL mint must be backed by a real deposit into the bridge wallet ----
async function verifyMint(provider, logEntry, depositAddrs, legacy, L, usedTxids) {
  const txHash = logEntry.transactionHash;
  const value = ethers.BigNumber.from(logEntry.data);
  if (legacy[txHash.toLowerCase()]) return { ok: true, legacy: true, value };
  const tx = await provider.getTransaction(txHash);
  if (!tx || !tx.to || MINT_CALLERS.indexOf(tx.to.toLowerCase()) === -1) {
    return { ok: false, value, why: "minted by " + (tx && tx.to) + ", not the bridge" };
  }
  if (tx.data.slice(0, 10) !== MINT_SELECTOR) return { ok: false, value, why: "not a mintFromXCL call" };
  const args = MINT_IFACE.decodeFunctionData("mintFromXCL", tx.data);
  if (!args.amountWei.eq(value)) return { ok: false, value, why: "minted amount differs from call" };
  // The id is the XCL txid, or for a further deposit output of the same transaction
  // keccak256("xcl-bridge-output", txid, vout) (scanner.js, audit finding 8).
  let xclTxid = args.xclTxid.slice(2);
  let wtx;
  try { wtx = await xclRpc("gettransaction", [xclTxid, true]); } catch (e) {
    const out = await resolveOutputId(args.xclTxid.toLowerCase());
    if (!out) return { ok: false, value, why: "XCL tx " + xclTxid + " not in the bridge wallet" };
    xclTxid = out.txid;
    try { wtx = await xclRpc("gettransaction", [xclTxid, true]); } catch (e2) {
      return { ok: false, value, why: "XCL tx " + xclTxid + " not in the bridge wallet" };
    }
  }
  if (!(wtx.confirmations >= L.xclMinConfirmations)) return { ok: false, value, why: "XCL tx " + xclTxid + " has " + wtx.confirmations + " confirmations" };
  // Backed = paid to an address this bridge wallet holds keys for (including deposit addresses issued
  // before deposits.json existed), or to a recorded deposit address (some early ones are watch-only here).
  let paidIn = ZERO;
  for (const d of wtx.details || []) {
    if (d.category !== "receive") continue;
    if (!d.involvesWatchonly || depositAddrs[d.address]) paidIn = paidIn.add(satsFromXclNumber(d.amount));
  }
  const prior = usedTxids[xclTxid] ? ethers.BigNumber.from(usedTxids[xclTxid]) : ZERO;
  if (prior.add(weiToSats(value)).gt(paidIn)) {
    return { ok: false, value, why: "mint of " + satsToXcl(weiToSats(value)) + " XCL but XCL tx " + xclTxid + " paid only " + satsToXcl(paidIn) + " into the bridge wallet" };
  }
  usedTxids[xclTxid] = prior.add(weiToSats(value)).toString();
  return { ok: true, value, xclTxid };
}

async function scanMints(provider, st, toBlock) {
  const L = limits();
  const depositAddrs = readJson(DEPOSITS_FILE, {});
  const legacy = {};
  for (const h of (readJson(LEGACY_FILE, { mints: [] }).mints || [])) legacy[String(h.tx || h).toLowerCase()] = true;
  st.mints.usedTxids = st.mints.usedTxids || {};
  let verified = ethers.BigNumber.from(st.mints.verifiedWei || "0");
  let legacyWei = ethers.BigNumber.from(st.mints.legacyWei || "0");
  let chunk = L.logChunk;
  for (let from = st.mints.lastBlock + 1; from <= toBlock; from += chunk) {
    const to = Math.min(from + chunk - 1, toBlock);
    let logs;
    try {
      logs = await provider.getLogs({ address: WXCL, topics: [TRANSFER_TOPIC, ZERO_TOPIC], fromBlock: from, toBlock: to });
    } catch (e) {
      if (chunk <= 500) throw e;
      chunk = Math.max(500, Math.floor(chunk / 4)); // RPC timed out: ask for a smaller range and retry
      from -= chunk; continue;
    }
    for (const lg of logs) {
      const r = await verifyMint(provider, lg, depositAddrs, legacy, L, st.mints.usedTxids);
      st.mints.count += 1;
      if (r.ok && r.legacy) legacyWei = legacyWei.add(r.value);
      else if (r.ok) verified = verified.add(r.value);
      else {
        const bad = { tx: lg.transactionHash, block: lg.blockNumber, xcl: satsToXcl(weiToSats(r.value)), why: r.why };
        st.mints.bad.push(bad);
        log("UNBACKED MINT", JSON.stringify(bad));
      }
    }
    st.mints.lastBlock = to;
    if (chunk < L.logChunk) chunk = Math.min(L.logChunk, chunk * 2); // grow back after a slow patch
  }
  st.mints.verifiedWei = verified.toString();
  st.mints.legacyWei = legacyWei.toString();
  if (st.mints.bad.length && !AUDIT) pauseReleases(st.mints.bad.length + " wXCL mint(s) not backed by a bridge deposit, first: " + st.mints.bad[0].tx);
}

function releasedLast24h(st) {
  const cutoff = Date.now() - 24 * 3600 * 1000;
  st.releaseLog = st.releaseLog.filter((r) => r.t >= cutoff);
  return st.releaseLog.reduce((a, r) => a.add(ethers.BigNumber.from(r.sats)), ZERO);
}

// Wallet sends tagged "burn <key>", newest first, across the whole wallet history.
async function taggedSends(keys) {
  const want = {}; keys.forEach((k) => { want["burn " + k] = k; });
  const found = {};
  for (let skip = 0; ; skip += 500) {
    const page = await xclRpc("listtransactions", ["*", 500, skip, false]);
    for (const t of page) if (t.category === "send" && want[t.comment] && !found[want[t.comment]]) found[want[t.comment]] = t.txid;
    if (page.length < 500 || Object.keys(found).length === keys.length) break;
  }
  return found;
}

const SEND_UNCERTAIN_MIN = Number(process.env.SEND_UNCERTAIN_MIN || 30);

// Settle payouts whose send has an unknown outcome (crash, timeout, lost reply). Runs every loop.
// Paid if the wallet has the tagged send. Queued again only if it still has none after
// SEND_UNCERTAIN_MIN minutes; until then the payout waits and nothing is re-sent.
async function resolveSending(st) {
  const sending = Object.keys(st.processed).filter((k) => st.processed[k].status === "sending");
  if (!sending.length) return 0;
  const found = await taggedSends(sending); // throws if the wallet can't be read: then nothing changes
  let waiting = 0;
  for (const k of sending) {
    const p = st.processed[k];
    if (found[k]) {
      Object.assign(p, { status: "paid", xclTxid: found[k], paidAt: new Date().toISOString() });
      if (!st.releaseLog.some((r) => r.key === k)) st.releaseLog.push({ t: Date.now(), sats: p.sats, key: k });
      log("Payout confirmed in wallet", k, found[k]);
    } else if (Date.now() - (p.sendingAtMs || Date.parse(p.sendingAt || 0)) > SEND_UNCERTAIN_MIN * 60000) {
      Object.assign(p, { status: "queued", requeuedAt: new Date().toISOString() });
      log("No wallet send for", k, "after", SEND_UNCERTAIN_MIN, "min; queued again");
    } else waiting++;
  }
  saveStateAtomic(st);
  return waiting;
}

async function main() {
  const provider = new ethers.providers.JsonRpcProvider(SIDECHAIN_RPC_URL, Number(CHAIN_ID));
  const net = await provider.getNetwork();
  const bridge = new ethers.Contract(BRIDGE_CONTRACT, BRIDGE_ABI, provider);
  const token = new ethers.Contract(WXCL, TOKEN_ABI, provider);
  const st = loadState();
  log("Burn relayer connected. chainId=" + net.chainId + " bridge=" + BRIDGE_CONTRACT + " hardMax=" + hardMax + " limits=" + JSON.stringify(limits()) + (AUDIT ? " AUDIT MODE" : ""));

  if (AUDIT) {
    const latest = await provider.getBlockNumber();
    await scanMints(provider, st, latest);
    const supply = await token.totalSupply();
    const bal = await xclRpc("getbalances", []);
    console.log(JSON.stringify({
      mintsChecked: st.mints.count, verifiedXcl: satsToXcl(weiToSats(ethers.BigNumber.from(st.mints.verifiedWei))),
      legacyXcl: satsToXcl(weiToSats(ethers.BigNumber.from(st.mints.legacyWei))), unbacked: st.mints.bad,
      wxclSupply: ethers.utils.formatEther(supply), reserveTrusted: bal.mine.trusted,
    }, null, 2));
    return; // audit never saves state and never pays
  }
  await resolveSending(st);

  while (true) {
    try {
      const L = limits();
      const latest = await provider.getBlockNumber();
      const safeTo = latest - L.chaosConfirmations;

      // 1. New burns -> queue (nothing is paid here)
      const fromBlock = Math.max(st.lastScannedBlock + 1, startBlock);
      if (fromBlock <= safeTo) {
        for (let s = fromBlock; s <= safeTo; s += 2000) {
          const e = Math.min(s + 1999, safeTo);
          const events = await bridge.queryFilter(bridge.filters.Burned(), s, e);
          for (const ev of events) {
            const key = ev.transactionHash + ":" + ev.logIndex;
            if (st.processed[key]) continue;
            const sats = weiToSats(ev.args.amount);
            const rec = { burnId: ev.args.burnId.toString(), from: ev.args.from, xclAddress: ev.args.xclAddress,
              amountWei: ev.args.amount.toString(), sats: sats.toString(), xclAmount: satsToXcl(sats),
              evmTx: ev.transactionHash, logIndex: ev.logIndex, block: ev.blockNumber, seenAt: new Date().toISOString() };
            if (sats.lte(0)) Object.assign(rec, { skipped: true, reason: "zero_sats" });
            else if (typeof rec.xclAddress !== "string" || !(await xclRpc("validateaddress", [rec.xclAddress.trim()])).isvalid) Object.assign(rec, { skipped: true, reason: "bad_xcl_address" });
            else if (Number(rec.xclAmount) > hardMax) Object.assign(rec, { blocked: true, reason: "over_max_payout" });
            else rec.status = "queued";
            st.processed[key] = rec;
            log("Burn seen", key, rec.xclAmount, "XCL ->", rec.xclAddress, rec.status || rec.reason);
          }
          st.lastScannedBlock = e;
          saveStateAtomic(st);
        }
      }

      // 2. Mint provenance up to the newest block we may pay from
      await scanMints(provider, st, safeTo);
      saveStateAtomic(st);

      // 3. Settle uncertain sends first; while any is unresolved, pay nothing else.
      if (await resolveSending(st)) { await new Promise((r) => setTimeout(r, pollMs)); continue; }

      // 4. Pay queued burns, oldest first, while every guard holds
      const queue = Object.keys(st.processed).filter((k) => st.processed[k].status === "queued")
        .sort((a, b) => (st.processed[a].block - st.processed[b].block) || (st.processed[a].logIndex - st.processed[b].logIndex));
      for (const key of queue) {
        if (isPaused()) break;
        const p = st.processed[key];
        const sats = ethers.BigNumber.from(p.sats);
        // Reserve: wXCL still out + every burn not yet paid must be covered by XCL in the bridge wallet.
        const supplySats = weiToSats(await token.totalSupply());
        let unpaid = ZERO;
        for (const k of Object.keys(st.processed)) if (st.processed[k].status === "queued") unpaid = unpaid.add(ethers.BigNumber.from(st.processed[k].sats));
        const bal = await xclRpc("getbalances", []);
        const reserve = satsFromXclNumber(bal.mine.trusted);
        const tol = satsFromXclNumber(L.reserveToleranceXcl);
        if (supplySats.add(unpaid).gt(reserve.add(tol))) {
          pauseReleases("reserve check failed: wXCL supply " + satsToXcl(supplySats) + " + unpaid burns " + satsToXcl(unpaid) + " > reserve " + satsToXcl(reserve));
          break;
        }
        // Daily cap
        const used = releasedLast24h(st);
        const cap = satsFromXclNumber(L.dailyReleaseXcl);
        if (!(used.isZero() || used.add(sats).lte(cap))) { if (p.holdReason !== "daily_limit_queue") { p.holdReason = "daily_limit_queue"; log("Queued for daily cap", key, p.xclAmount); } break; }
        // Send, idempotently
        p.status = "sending"; p.sendingAtMs = Date.now(); p.sendingAt = new Date(p.sendingAtMs).toISOString(); delete p.holdReason;
        saveStateAtomic(st);
        try {
          const txid = await xclRpc("sendtoaddress", [p.xclAddress.trim(), satsToXcl(sats), "burn " + key]);
          Object.assign(p, { status: "paid", xclTxid: txid, paidAt: new Date().toISOString() });
          st.releaseLog.push({ t: Date.now(), sats: sats.toString(), key });
          log("XCL payout sent", key, p.xclAmount, "->", p.xclAddress, txid);
        } catch (err) {
          if (err.definitive) {
            Object.assign(p, { status: "queued", lastError: err.message, failedAt: new Date().toISOString() });
            log("PAYOUT REFUSED by node (will retry)", key, err.message);
          } else {
            // The node may have sent it. Stay "sending"; resolveSending decides from the wallet.
            Object.assign(p, { lastError: err.message, uncertainAt: new Date().toISOString() });
            log("PAYOUT OUTCOME UNKNOWN (not re-sending; checking wallet)", key, err.message);
          }
          saveStateAtomic(st);
          break;
        }
        saveStateAtomic(st);
      }
    } catch (err) {
      console.error(new Date().toISOString(), "Loop error:", err.message);
    }
    await new Promise((r) => setTimeout(r, pollMs));
  }
}

if (require.main === module) main().catch((e) => { console.error(e); process.exit(1); });
module.exports = { resolveSending, taggedSends, xclRpc, _main: main };
