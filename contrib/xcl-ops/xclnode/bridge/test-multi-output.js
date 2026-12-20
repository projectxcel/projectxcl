// Run: node test-multi-output.js .   (simulates the chain; touches nothing real)
// Audit finding 8: one XCL transaction paying several deposit outputs must mint each of them,
// with the plain txid for the first deposit output and a distinct id for each further one.
const Module = require('module'); const path = require('path'); const fs = require('fs');
const DIR = process.argv[2] || '.'; const WORK = fs.mkdtempSync('/tmp/btc-');
for (const f of ['scanner.js', 'bridge-limits.json']) fs.copyFileSync(path.join(DIR, f), path.join(WORK, f));
let NOW = Date.parse('2026-12-20T12:00:00Z'); Date.now = () => NOW;

// Tiny BigNumber stand-in (wei as BigInt).
const BN = (v) => ({ v: BigInt(typeof v === 'object' && v.v != null ? v.v : v), gt(o) { return this.v > BN(o).v; }, toString() { return this.v.toString(); } });
const WEI = 10n ** 10n; // sats -> wei (8 -> 18 decimals)

const chain = []; let hc = 0;
function blk(txs = []) { chain.push({ hash: 'h' + (hc++), diff: 100, time: NOW / 1000 | 0, tx: txs }); NOW += 60000; }
let deposits = {}, state = {};
const calls = { bridge: [], controller: [] }; const seen = {};
const ctl = { paused: false, maxPerMint: 25000n * 10n ** 18n, room: 25000n * 10n ** 18n };
const stubs = {
  dotenv: { config() {} },
  './logger': { info() {}, debug() {}, warn() {}, error() {} },
  './xclRpc': { makeClient: () => ({ call: async (m, a) => {
    if (m === 'getblockcount') return chain.length - 1;
    if (m === 'getblockhash') { if (!chain[a[0]]) throw new Error('no block'); return chain[a[0]].hash; }
    const h = chain.findIndex((b) => b.hash === a[0]);
    if (m === 'getblockheader') return { difficulty: chain[h].diff, time: chain[h].time };
    if (m === 'getblock') return { tx: chain[h].tx.map((t) => ({ txid: t.txid, vout: (t.outs || [[t.addr, t.value]]).map((o) => ({ value: o[1], scriptPubKey: { address: o[0] } })) })) };
    if (m === 'gettransaction') { for (const b of chain) for (const t of b.tx) if (t.txid === a[0]) return { details: (t.outs || [[t.addr, t.value]]).map((o, i) => ({ category: 'receive', address: o[0], amount: o[1], vout: i })) }; throw new Error('not in wallet'); }
  } }) },
  './db': { loadDeposits: () => deposits, saveDeposits: (d) => { deposits = d; }, loadState: () => state, saveState: (s) => { state = s; } },
  './utils': { satsToMintWei: (s) => BigInt(s) * WEI, toBytes32Txid: (t) => '0x' + t },
  './bridgeAbi.json': [],
  ethers: { ethers: { BigNumber: { from: BN }, utils: require('ethers').ethers.utils, providers: { JsonRpcProvider: function () {} }, Wallet: function () {},
    Contract: function (addr) {
      const who = addr === 'CTL' ? 'controller' : 'bridge';
      return {
        mintFromXCL: async (tx, to, amt) => {
          if (seen[tx]) throw new Error('Deposit already processed');
          seen[tx] = true;
          calls[who].push([tx, Number(BigInt(amt) / WEI) / 1e8]);
          return { hash: '0x', wait: async () => ({ blockNumber: 1, transactionHash: '0xm' }) };
        },
        paused: async () => ctl.paused,
        maxPerMint: async () => BN(ctl.maxPerMint),
        remainingToday: async () => BN(ctl.room),
      };
    } } },
};
const origLoad = Module._load;
Module._load = function (req) { if (stubs[req]) return stubs[req]; return origLoad.apply(this, arguments); };
Object.assign(process.env, { SIDECHAIN_RPC_URL: 'x', BRIDGE_CONTRACT: 'BRIDGE', RELAYER_PRIVATE_KEY: 'x', GAS_DRIP_URL: 'off' });
const S = require(path.join(WORK, 'scanner.js'));
const { ethers } = require('ethers');
const run = async () => { await S.scanOnce(); };
const reasons = () => Object.values(state.pending || {}).map((d) => Number(d.sats) / 1e8 + ':' + d.reason).join(',');
let fails = 0; const ok = (c, m) => { console.log((c ? 'PASS ' : 'FAIL ') + m); if (!c) fails++; };

(async () => {
  for (let i = 0; i < 200; i++) blk();
  state.lastHeight = 190;
  for (const a of ['A', 'B', 'C']) deposits[a] = { evmTo: '0xU' + a };

  const T1 = 'aa'.repeat(32), T2 = 'bb'.repeat(32);
  // one tx: output 0 change (not a deposit), output 1 -> A, output 2 -> B, output 3 -> A again
  blk([{ txid: T1, outs: [['CHANGE', 7], ['A', 10], ['B', 20], ['A', 30]] }]); for (let i = 0; i < 12; i++) blk(); await run();
  const ids = calls.bridge.map((c) => c[0]);
  ok(calls.bridge.length === 3, 'all three deposit outputs of one tx minted (' + calls.bridge.map((c) => c[1]).join(', ') + ' XCL)');
  ok(ids.filter((x) => x === '0x' + T1).length === 1 && calls.bridge.find((c) => c[0] === '0x' + T1)[1] === 10, 'first deposit output (vout 1) uses the plain txid, as all earlier mints did');
  const want = (v) => ethers.utils.solidityKeccak256(['string', 'bytes32', 'uint32'], ['xcl-bridge-output', '0x' + T1, v]);
  ok(ids.indexOf(want(2)) !== -1 && ids.indexOf(want(3)) !== -1, 'outputs 2 and 3 use their own ids');
  ok(Object.keys(state.pending || {}).length === 0 && !Object.values(deposits).some((r) => r.status === 'mint_error'), 'nothing stuck or failed');
  // single-output tx: unchanged behaviour
  blk([{ txid: T2, value: 5, addr: 'C' }]); for (let i = 0; i < 12; i++) blk(); await run();
  ok(calls.bridge.length === 4 && calls.bridge[3][0] === '0x' + T2, 'single-deposit tx still mints with its plain txid');
  // rescanning the same block does not mint again
  state.lastHeight = 195; await run();
  ok(calls.bridge.length === 4, 'rescan mints nothing twice');
  console.log(fails ? fails + ' FAILED' : 'all passed');
  process.exit(fails ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(1); });
