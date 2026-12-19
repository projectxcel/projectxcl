import express from "express";
import helmet from "helmet";
import cors from "cors";
import morgan from "morgan";
import { LRUCache } from "lru-cache";
import { ethers } from "ethers";

const {
  RPC_URL,
  CHAIN_ID,
  FAUCET_PRIVATE_KEY,
  PAYOUT_WEI,
  COOLDOWN_SECONDS,
  MAX_PER_IP_PER_WINDOW,
  MAX_PER_ADDR_PER_WINDOW,
  ALLOWED_ORIGIN,
  PORT
} = process.env;

if (!RPC_URL) throw new Error("RPC_URL missing");
if (!CHAIN_ID) throw new Error("CHAIN_ID missing");
if (!FAUCET_PRIVATE_KEY) throw new Error("FAUCET_PRIVATE_KEY missing");
if (!PAYOUT_WEI) throw new Error("PAYOUT_WEI missing");

const app = express();
app.use(helmet());
app.use(express.json({ limit: "50kb" }));
app.use(morgan("combined"));

app.use(
  cors({
    origin: (origin, cb) => {
      // allow no-origin (curl/postman) + your site
      if (!origin) return cb(null, true);
      if (!ALLOWED_ORIGIN) return cb(null, true);
      return cb(null, origin === ALLOWED_ORIGIN);
    }
  })
);

const provider = new ethers.JsonRpcProvider(RPC_URL, Number(CHAIN_ID));
const wallet = new ethers.Wallet(FAUCET_PRIVATE_KEY, provider);

const cooldown = Number(COOLDOWN_SECONDS || "86400");
const maxIp = Number(MAX_PER_IP_PER_WINDOW || "1");
const maxAddr = Number(MAX_PER_ADDR_PER_WINDOW || "1");

// In-memory windowed counters (good enough for now; later we can swap Redis)
const ipCache = new LRUCache({ max: 100000, ttl: cooldown * 1000 });
const addrCache = new LRUCache({ max: 100000, ttl: cooldown * 1000 });

// All sends from the faucet wallet go through one queue so concurrent requests never reuse a nonce.
// The nonce is tracked here, so back-to-back sends never ask the node for a stale one.
let sendChain = Promise.resolve();
let nextNonce = null;
function sendSerial(txReq) {
  const run = sendChain.then(async () => {
    if (nextNonce === null) nextNonce = await provider.getTransactionCount(wallet.address, "pending");
    try {
      const tx = await wallet.sendTransaction({ ...txReq, nonce: nextNonce });
      nextNonce += 1;
      return tx;
    } catch (e) {
      nextNonce = null; // re-read from the node on the next send
      throw e;
    }
  });
  sendChain = run.catch(() => {});
  return run;
}
// Global daily cap on public drips (independent of IP and address).
const DAILY_CAP = Number(process.env.FAUCET_DAILY_CAP || "500");
let capDay = "", capCount = 0;
function underDailyCap() {
  const d = new Date().toISOString().slice(0, 10);
  if (d !== capDay) { capDay = d; capCount = 0; }
  return capCount < DAILY_CAP;
}

function hit(cache, key, max) {
  const cur = cache.get(key) || 0;
  if (cur >= max) return false;
  cache.set(key, cur + 1);
  return true;
}

app.get("/api/health", async (req, res) => {
  try {
    const [bn, bal] = await Promise.all([
      provider.getBlockNumber(),
      provider.getBalance(wallet.address)
    ]);
    res.json({
      ok: true,
      chainId: Number(CHAIN_ID),
      blockNumber: bn,
      faucetAddress: wallet.address,
      faucetBalanceWei: bal.toString()
    });
  } catch (e) {
    res.status(500).json({ ok: false, error: String(e?.message || e) });
  }
});

app.post("/api/request", async (req, res) => {
  try {
    // nginx overwrites X-Real-IP with the real peer address; never trust X-Forwarded-For.
    const ip = String(req.headers["x-real-ip"] || req.socket.remoteAddress || "").trim();

    const { address } = req.body || {};
    if (!address || !ethers.isAddress(address)) {
      return res.status(400).json({ ok: false, error: "Invalid address" });
    }

    const addr = ethers.getAddress(address);

    if (!hit(ipCache, `ip:${ip}`, maxIp)) {
      return res.status(429).json({ ok: false, error: "Rate limit: IP cooldown active" });
    }
    if (!hit(addrCache, `addr:${addr}`, maxAddr)) {
      return res.status(429).json({ ok: false, error: "Rate limit: address cooldown active" });
    }

    if (!underDailyCap()) {
      return res.status(429).json({ ok: false, error: "Faucet daily limit reached, try again tomorrow" });
    }
    capCount += 1;
    // Send payout
    const tx = await sendSerial({
      to: addr,
      value: BigInt(PAYOUT_WEI)
    });

    return res.json({ ok: true, to: addr, txHash: tx.hash });
  } catch (e) {
    return res.status(500).json({ ok: false, error: String(e?.message || e) });
  }
});


// ---------- Auto-gas for new bridge users ----------
// The bridge scanner (xclnode) calls this after minting wXCL. It sends a one-time
// GAS_DRIP_WEI of CHAOS to wallets that hold wXCL but have (almost) no CHAOS for gas.
// Only callers in GAS_DRIP_ALLOW_IPS may use it (nginx also restricts the path).
const DRIP_WEI = BigInt(process.env.GAS_DRIP_WEI || "500000000000000000");             // 0.5 CHAOS
const DRIP_MAX_BALANCE_WEI = BigInt(process.env.GAS_DRIP_MAX_BALANCE_WEI || "50000000000000000"); // only if < 0.05 CHAOS
const DRIP_DAILY_CAP = Number(process.env.GAS_DRIP_DAILY_CAP || "500");
const DRIP_ALLOW_IPS = (process.env.GAS_DRIP_ALLOW_IPS || "143.198.113.12").split(",").map((x) => x.trim()).filter(Boolean);
const WXCL_ADDRESS = process.env.WXCL_ADDRESS || "0xe0Bc89DD2236a8705CDb4D625961c498b0802AF0";
const wxcl = new ethers.Contract(WXCL_ADDRESS, ["function balanceOf(address) view returns (uint256)"], provider);
const dripCache = new LRUCache({ max: 200000, ttl: 30 * 86400 * 1000 });
let dripDay = "", dripCount = 0;

app.post("/api/gas-drip", async (req, res) => {
  try {
    const caller = String(req.headers["x-real-ip"] || req.socket.remoteAddress || "").trim();
    if (!DRIP_ALLOW_IPS.includes(caller)) {
      return res.status(403).json({ ok: false, error: "Forbidden" });
    }
    const { address } = req.body || {};
    if (!address || !ethers.isAddress(address)) {
      return res.status(400).json({ ok: false, error: "Invalid address" });
    }
    const addr = ethers.getAddress(address);

    const today = new Date().toISOString().slice(0, 10);
    if (today !== dripDay) { dripDay = today; dripCount = 0; }
    if (dripCount >= DRIP_DAILY_CAP) {
      return res.status(429).json({ ok: false, error: "Daily gas-drip cap reached" });
    }
    if (dripCache.has(addr)) {
      return res.json({ ok: true, skipped: "already dripped" });
    }
    const [bal, wx] = await Promise.all([provider.getBalance(addr), wxcl.balanceOf(addr)]);
    if (bal >= DRIP_MAX_BALANCE_WEI) {
      dripCache.set(addr, true);
      return res.json({ ok: true, skipped: "already has gas" });
    }
    if (wx === 0n) {
      return res.json({ ok: true, skipped: "no wXCL balance" });
    }
    dripCache.set(addr, true);
    dripCount++;
    const tx = await sendSerial({ to: addr, value: DRIP_WEI });
    console.log(`gas-drip ${addr} ${DRIP_WEI} ${tx.hash}`);
    return res.json({ ok: true, to: addr, amountWei: DRIP_WEI.toString(), txHash: tx.hash });
  } catch (e) {
    return res.status(500).json({ ok: false, error: String(e?.message || e) });
  }
});

app.listen(Number(PORT || "8080"), () => {
  console.log(`Faucet API listening on ${PORT || 8080}`);
});
