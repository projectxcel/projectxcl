// Run: node test-controller-mode.js .   (simulates the chain; touches nothing real)
// Checks scanner.js with MINT_CONTROLLER set: mints go to the controller, and the scanner holds
// deposits (instead of sending txs that would revert) when the controller is paused or out of room.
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
const calls = { bridge: [], controller: [] };
const ctl = { paused: false, maxPerMint: 25000n * 10n ** 18n, room: 25000n * 10n ** 18n };
const stubs = {
  dotenv: { config() {} },
  './logger': { info() {}, debug() {}, warn() {}, error() {} },
  './xclRpc': { makeClient: () => ({ call: async (m, a) => {
    if (m === 'getblockcount') return chain.length - 1;
    if (m === 'getblockhash') { if (!chain[a[0]]) throw new Error('no block'); return chain[a[0]].hash; }
    const h = chain.findIndex((b) => b.hash === a[0]);
    if (m === 'getblockheader') return { difficulty: chain[h].diff, time: chain[h].time };
    if (m === 'getblock') return { tx: chain[h].tx.map((t) => ({ txid: t.txid, vout: [{ value: t.value, scriptPubKey: { address: t.addr } }] })) };
  } }) },
  './db': { loadDeposits: () => deposits, saveDeposits: (d) => { deposits = d; }, loadState: () => state, saveState: (s) => { state = s; } },
  './utils': { satsToMintWei: (s) => BigInt(s) * WEI, toBytes32Txid: (t) => t },
  './bridgeAbi.json': [],
  ethers: { ethers: { BigNumber: { from: BN }, providers: { JsonRpcProvider: function () {} }, Wallet: function () {},
    Contract: function (addr) {
      const who = addr === 'CTL' ? 'controller' : 'bridge';
      return {
        mintFromXCL: async (tx, to, amt) => {
          calls[who].push([tx, Number(BigInt(amt) / WEI) / 1e8]);
          if (who === 'controller') ctl.room -= BigInt(amt);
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
Object.assign(process.env, { SIDECHAIN_RPC_URL: 'x', BRIDGE_CONTRACT: 'BRIDGE', MINT_CONTROLLER: 'CTL', RELAYER_PRIVATE_KEY: 'x', GAS_DRIP_URL: 'off' });
const S = require(path.join(WORK, 'scanner.js'));
const run = async () => { await S.scanOnce(); };
const reasons = () => Object.values(state.pending || {}).map((d) => Number(d.sats) / 1e8 + ':' + d.reason).join(',');
let fails = 0; const ok = (c, m) => { console.log((c ? 'PASS ' : 'FAIL ') + m); if (!c) fails++; };

(async () => {
  for (let i = 0; i < 200; i++) blk();
  state.lastHeight = 190;
  for (const a of ['A', 'B', 'C', 'D']) deposits[a] = { evmTo: '0xU' + a };

  blk([{ txid: 't1', value: 50, addr: 'A' }]); for (let i = 0; i < 9; i++) blk(); await run();
  ok(calls.controller.length === 1 && calls.bridge.length === 0, 'mint goes through the controller, not the bridge');

  ctl.paused = true;
  blk([{ txid: 't2', value: 40, addr: 'B' }]); for (let i = 0; i < 9; i++) blk(); await run();
  ok(calls.controller.length === 1 && /controller_paused/.test(reasons()), 'controller paused: deposit held, no tx sent (' + reasons() + ')');
  ctl.paused = false; await run();
  ok(calls.controller.length === 2, 'controller unpaused: held deposit mints');

  ctl.room = 10n * 10n ** 18n; // only 10 wXCL of room left today
  blk([{ txid: 't3', value: 30, addr: 'C' }]); for (let i = 0; i < 9; i++) blk(); await run();
  ok(calls.controller.length === 2 && /controller_daily_limit/.test(reasons()), 'out of daily room: deposit held (' + reasons() + ')');
  ctl.room = 25000n * 10n ** 18n; await run();
  ok(calls.controller.length === 3, 'room back: held deposit mints');

  ctl.maxPerMint = 20n * 10n ** 18n; // owner lowered the per-mint max to 20
  blk([{ txid: 't4', value: 60, addr: 'D' }, { txid: 't5', value: 5, addr: 'A' }]); for (let i = 0; i < 9; i++) blk(); await run();
  ok(/60:controller_over_max/.test(reasons()) && calls.controller.some((c) => c[0] === 't5'),
    'over the per-mint max: 60 waits for the owner, 5 behind it still mints (' + reasons() + ')');

  console.log(fails ? fails + ' FAILED' : 'all passed');
  process.exit(fails ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(1); });
