// Run: node test-burn-uncertain.js .   (simulates the node and chain; touches nothing real)
// GHSA-2hqf-6rr5-2923: a payout whose sendtoaddress times out after the node sent it must never be
// paid twice. Drives burnScanner.js's real main loop against a fake node and a fake ChaosSnail.
const Module = require('module'); const path = require('path'); const fs = require('fs');
const DIR = path.resolve(process.argv[2] || '.');
const WORK = fs.mkdtempSync('/tmp/bst-');
for (const f of ['burnScanner.js', 'bridge-limits.json']) if (fs.existsSync(path.join(DIR, f))) fs.copyFileSync(path.join(DIR, f), path.join(WORK, f));
fs.writeFileSync(path.join(WORK, 'release-limits.json'), JSON.stringify({ chaosConfirmations: 1 }));
fs.writeFileSync(path.join(WORK, '.env'), '');
const realEthers = require('ethers').ethers;

let NOW = Date.parse('2026-12-20T12:00:00Z'); Date.now = () => NOW;
const sends = [];            // every send the node actually made
let walletTxs = [];          // what listtransactions returns
let mode = 'ok';             // ok | timeout_after_send | timeout_no_send | refuse
const node = async (method, params) => {
  if (method === 'validateaddress') return { isvalid: true };
  if (method === 'getbalances') return { mine: { trusted: 1000000 } };
  if (method === 'listtransactions') { const [, count, skip] = params; return walletTxs.slice(skip, skip + count); }
  if (method === 'sendtoaddress') {
    if (mode === 'refuse') { const e = new Error('500'); e.response = { status: 500, data: { error: { code: -6, message: 'Insufficient funds' } } }; throw e; }
    if (mode === 'timeout_no_send') { const e = new Error('timeout of 30000ms exceeded'); throw e; }
    const txid = 'tx' + (sends.length + 1);
    sends.push({ addr: params[0], amt: params[1], comment: params[2], txid });
    walletTxs.unshift({ category: 'send', comment: params[2], txid });
    if (mode === 'timeout_after_send') { const e = new Error('timeout of 30000ms exceeded'); throw e; }
    return txid;
  }
  throw new Error('unexpected ' + method);
};

const W = realEthers.BigNumber.from('1000000000000000000');
const burns = [];
let block = 100;
const stubs = {
  dotenv: { config() {} },
  axios: { post: async (url, body) => ({ data: { result: await node(body.method, body.params) } }) },
  ethers: { ethers: Object.assign({}, realEthers, {
    providers: { JsonRpcProvider: function () {
      return { getNetwork: async () => ({ chainId: 13371337 }), getBlockNumber: async () => block, getLogs: async () => [], getTransaction: async () => null };
    } },
    Contract: function (addr) {
      return {
        filters: { Burned: () => ({}) },
        queryFilter: async (f, from, to) => burns.filter((b) => b.blockNumber >= from && b.blockNumber <= to),
        totalSupply: async () => realEthers.BigNumber.from(0),
      };
    },
  }) },
};
const origLoad = Module._load;
Module._load = function (req) {
  if (req === 'axios') return stubs.axios;
  if (req === 'dotenv') return stubs.dotenv;
  if (req === 'ethers') {
    // node's own axios wrapper throws on HTTP 500 the way axios does; refuse mode is built in node()
    return stubs.ethers;
  }
  return origLoad.apply(this, arguments);
};
// axios rejects with the error from node(); wrap so that a thrown error propagates like axios
stubs.axios.post = async (url, body) => ({ data: { result: await node(body.method, body.params) } });

Object.assign(process.env, {
  XCL_RPC_URL: 'http://x', XCL_RPC_USER: 'u', XCL_RPC_PASS: 'p', SIDECHAIN_RPC_URL: 'http://c', CHAIN_ID: '13371337',
  BRIDGE_CONTRACT: '0xF343b089B78B6838d693d4baAcACf4C7F288da34', BURN_START_BLOCK: '1', BURN_POLL_INTERVAL_MS: '1',
  BURN_STATE_PATH: path.join(WORK, 'burn_state.json'), DEPOSITS_DB_PATH: path.join(WORK, 'deposits.json'), MAX_PAYOUT_XCL: '50000',
});
fs.writeFileSync(path.join(WORK, 'deposits.json'), '{}');

let fails = 0; const ok = (c, m) => { console.log((c ? 'PASS ' : 'FAIL ') + m); if (!c) fails++; };
const S = require(path.join(WORK, 'burnScanner.js'));
const state = () => JSON.parse(fs.readFileSync(process.env.BURN_STATE_PATH, 'utf8'));
const burn = (n, xcl) => { burns.push({ transactionHash: '0xb' + n, logIndex: 0, blockNumber: ++block, args: { burnId: realEthers.BigNumber.from(n), from: '0xU', xclAddress: 'xcl1dest' + n, amount: W.mul(xcl) } }); block += 2; };

// Run the real main loop for a short while, then stop it.
async function runLoop(ms) {
  const realTimeout = global.setTimeout;
  let stop = false; const deadline = Date.now() + ms;
  global.setTimeout = (fn, t) => realTimeout(() => { if (Date.now() > deadline) stop = true; if (!stop) fn(); }, 0);
  S._main().catch((e) => console.error('main error', e.message));
  await new Promise((r) => realTimeout(r, 300));
  stop = true; global.setTimeout = realTimeout;
}

(async () => {
  // main() is not exported; run it through require.main trick: call the module's main via a child require
  const mainSrc = fs.readFileSync(path.join(WORK, 'burnScanner.js'), 'utf8');
  ok(/module\.exports = \{ resolveSending/.test(mainSrc), 'burnScanner exports its helpers and only runs main when started directly');

  // --- resolveSending unit checks on a hand-made state ---
  const st = { processed: {}, releaseLog: [] };
  fs.writeFileSync(process.env.BURN_STATE_PATH, '{}');
  st.processed.A = { status: 'sending', sats: '100000000', sendingAt: new Date(NOW).toISOString() };
  st.processed.B = { status: 'sending', sats: '200000000', sendingAt: new Date(NOW).toISOString() };
  walletTxs = [{ category: 'send', comment: 'burn A', txid: 'txA' }];
  for (let i = 0; i < 1200; i++) walletTxs.push({ category: 'receive', comment: '', txid: 'r' + i }); // older history beyond 1000
  walletTxs.push({ category: 'send', comment: 'burn Z', txid: 'txZ' });
  let waiting = await S.resolveSending(st);
  ok(st.processed.A.status === 'paid' && st.processed.A.xclTxid === 'txA', 'tagged send found in wallet -> marked paid, not re-sent');
  ok(st.processed.B.status === 'sending' && waiting === 1, 'no tagged send yet and under 30 min -> stays "sending" (no resend)');
  NOW += 31 * 60000; waiting = await S.resolveSending(st);
  ok(st.processed.B.status === 'queued' && waiting === 0, 'still no tagged send after 30 min -> queued again');
  st.processed.C = { status: 'sending', sats: '1', sendingAt: new Date(NOW).toISOString() };
  walletTxs.push({ category: 'send', comment: 'burn C', txid: 'txC' }); // far back in history (beyond 1000)
  await S.resolveSending(st);
  ok(st.processed.C.status === 'paid', 'finds a tagged send deeper than 1000 entries (pages through history)');

  // --- RPC error classification ---
  mode = 'refuse';
  try { await S.xclRpc('sendtoaddress', ['a', 1, 'x']); } catch (e) { ok(e.definitive === true, 'node refusal (RPC error) is definite'); }
  mode = 'timeout_no_send';
  try { await S.xclRpc('sendtoaddress', ['a', 1, 'x']); } catch (e) { ok(e.definitive === false, 'timeout is NOT definite'); }

  // --- the real main loop: send times out AFTER the node sent the coins ---
  fs.writeFileSync(process.env.BURN_STATE_PATH, '{}');
  walletTxs = []; sends.length = 0; mode = 'timeout_after_send';
  burn(1, 10); block += 5;
  await runLoop(200);
  let s1 = state(); const k1 = '0xb1:0';
  ok(sends.length === 1, 'loop with a timed-out send: the node sent exactly once (sent ' + sends.length + ')');
  ok(s1.processed[k1] && s1.processed[k1].status === 'paid', 'the timed-out payout is settled as paid from the wallet (' + (s1.processed[k1] || {}).status + ')');
  // more loops, and a restart, must not send it again
  mode = 'ok'; await runLoop(200);
  ok(sends.length === 1, 'further loops never re-send it');

  // --- node refuses: queued and retried, sent once when the node accepts ---
  mode = 'refuse'; burn(2, 5); block += 5; await runLoop(150);
  let s2 = state(); const k2 = '0xb2:0';
  ok(s2.processed[k2].status === 'queued' && sends.length === 1, 'refused by the node -> back in the queue, nothing sent');
  mode = 'ok'; await runLoop(200);
  ok(sends.filter((x) => x.comment === 'burn ' + k2).length === 1 && state().processed[k2].status === 'paid', 'retried after refusal and paid once');

  // --- timeout and the node did NOT send: waits, no resend until 30 min, then pays once ---
  mode = 'timeout_no_send'; burn(3, 7); block += 5; await runLoop(150);
  const k3 = '0xb3:0';
  ok(state().processed[k3].status === 'sending' && !sends.some((x) => x.comment === 'burn ' + k3), 'timeout with no send -> held as "sending", not re-sent');
  mode = 'ok'; await runLoop(150);
  ok(!sends.some((x) => x.comment === 'burn ' + k3), 'still held inside the 30-minute window');
  NOW += 31 * 60000; await runLoop(250);
  ok(sends.filter((x) => x.comment === 'burn ' + k3).length === 1 && state().processed[k3].status === 'paid', 'after 30 min with no wallet send: queued again and paid exactly once');

  console.log(fails ? fails + ' FAILED' : 'all passed');
  process.exit(fails ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(1); });
