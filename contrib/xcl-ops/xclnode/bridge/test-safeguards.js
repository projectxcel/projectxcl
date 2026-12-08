// Run: node test-safeguards.js .   (simulates the chain; touches nothing real)
// Simulation harness for scanner.js with stubbed node RPC, EVM bridge and storage.
const Module = require('module'); const path = require('path'); const fs = require('fs');
const DIR = process.argv[2]; const WORK = fs.mkdtempSync('/tmp/btw-');
for (const f of ['scanner.js','bridge-limits.json']) fs.copyFileSync(path.join(DIR,f), path.join(WORK,f));
let NOW = Date.parse('2026-12-08T12:00:00Z'); const realNow = Date.now; Date.now = () => NOW;
const chain = []; // [{hash, diff, time, tx:[]}]
let hc = 0; function blk(diff, txs=[]) { chain.push({hash:'h'+(hc++), diff, time: NOW/1000|0, tx: txs}); NOW += 60000; }
const minted = []; let deposits = {}, state = {};
const stubs = {
  dotenv: { config(){} },
  './logger': { info(){}, debug(){}, warn(o,m){ log.push(['warn',m,o]) }, error(o,m){ log.push(['error',m,o]) } },
  './xclRpc': { makeClient: () => ({ call: async (m, a) => {
    if (m==='getblockcount') return chain.length-1;
    if (m==='getblockhash') { if (!chain[a[0]]) throw new Error('no block'); return chain[a[0]].hash; }
    const h = chain.findIndex(b=>b.hash===a[0]);
    if (m==='getblockheader') return { difficulty: chain[h].diff, time: chain[h].time };
    if (m==='getblock') return { tx: chain[h].tx.map(t=>({ txid:t.txid, vout:[{ value:t.value, scriptPubKey:{ address:t.addr }}] })) };
  }})},
  './db': { loadDeposits:()=>deposits, saveDeposits:d=>{deposits=d}, loadState:()=>state, saveState:s=>{state=s} },
  './utils': { satsToMintWei: s=>s, toBytes32Txid: t=>t },
  './bridgeAbi.json': [],
  ethers: { ethers: { BigNumber:{from:x=>x}, providers:{ JsonRpcProvider: function(){} }, Wallet: function(){}, Contract: function(){
    return { mintFromXCL: async (tx, to, amt) => { minted.push([tx, Number(amt)/1e8]); return { hash:'0x', wait: async()=>({blockNumber:1, transactionHash:'0xm'+minted.length}) }; } }; } },}
};
const log = [];
const origLoad = Module._load;
Module._load = function(req, parent, isMain) { if (stubs[req]) return stubs[req]; return origLoad.apply(this, arguments); };
process.env.SIDECHAIN_RPC_URL='x'; process.env.BRIDGE_CONTRACT='x'; process.env.RELAYER_PRIVATE_KEY='x'; process.env.GAS_DRIP_URL='off';
const S = require(path.join(WORK,'scanner.js'));
const run = async (n=1) => { for (let i=0;i<n;i++) await S.scanOnce(); };
const dep = (addr) => { deposits[addr] = { evmTo:'0xUSER_'+addr }; };
const pend = () => Object.values(state.pending||{}).map(d=>`${Number(d.sats)/1e8}:${d.reason}:c${d.confs}:w${d.workConfs}`);
let fails = 0; const ok = (c, msg) => { console.log((c?'PASS ':'FAIL ')+msg); if(!c) fails++; };

let deps2;
(async () => {
  // history: 200 normal blocks (diff 100)
  for (let i=0;i<200;i++) blk(100);
  state.lastHeight = 150;
  dep('A'); dep('B'); dep('C'); dep('D'); dep('E'); dep('F');

  // 1) small deposit, normal hashrate -> mints at 10 confs
  blk(100, [{txid:'t1', value:50, addr:'A'}]);
  for (let i=0;i<8;i++) blk(100); await run();
  ok(minted.length===0, '50 XCL not minted at 9 confs ('+pend()+')');
  blk(100); await run();
  ok(minted.length===1 && minted[0][1]===50, '50 XCL minted at 10 confs');

  // 2) stall: deposit, then the big miner leaves; blocks after it are cheap
  blk(100, [{txid:'t2', value:80, addr:'B'}]);
  for (let i=0;i<30;i++) blk(0.01); await run();
  ok(minted.length===1, '80 XCL waits while confirmations are cheap stall blocks ('+pend()+')');
  for (let i=0;i<9;i++) blk(100); await run();
  ok(minted.length===2 && minted[1][1]===80, '80 XCL mints once real work returns');

  // 3) daily cap queue: 1500 then 800 then 50 (FIFO)
  NOW += 25*3600*1000; // new 24h window
  for (let i=0;i<5;i++) blk(100);
  blk(100, [{txid:'t3', value:1500, addr:'C'}]);
  blk(100, [{txid:'t4', value:800, addr:'D'}]);
  blk(100, [{txid:'t5', value:50, addr:'E'}]);
  for (let i=0;i<250;i++) blk(100); await run();
  const m3 = minted.slice(2).map(x=>x[1]);
  ok(m3.join()==='1500', 'only 1500 minted; 800 queued for the cap and 50 waits behind it ('+pend()+')');
  NOW += 24*3600*1000; blk(100); await run();
  ok(minted.slice(2).map(x=>x[1]).join()==='1500,800,50', 'next day the queue clears in order: 800 then 50');

  // 4) 4-block reorg affecting a held deposit -> cooldown, deposit re-found, nothing lost
  NOW += 25*3600*1000;
  blk(100, [{txid:'t6', value:20, addr:'F'}]); for (let i=0;i<7;i++) blk(100); await run();
  const before = chain.length;
  chain.splice(before-4); for (let i=0;i<4;i++) blk(100); // replace last 4 blocks (deposit block stays)
  await run();
  ok(state.cooldownUntil > NOW, 'reorg of 4 blocks starts a cooldown');
  for (let i=0;i<5;i++) blk(100); await run();
  ok(!minted.some(x=>x[1]===20), '20 XCL not minted during cooldown ('+pend()+')');
  NOW += 7*3600*1000; blk(100); await run();
  ok(minted.some(x=>x[1]===20), '20 XCL mints after the cooldown');

  // 5) minted deposit disappears in a deep reorg -> pause, then auto-resume after 24h
  const idx = chain.findIndex(b=>b.tx.some(t=>t.txid==='t6'));
  chain.splice(idx); for (let i=0;i<40;i++) blk(100);
  await run();
  ok(fs.existsSync(path.join(WORK,'PAUSED')), 'reorg that removes a minted deposit pauses the bridge');
  fs.utimesSync(path.join(WORK,'PAUSED'), new Date(realNow()-25*3600e3), new Date(realNow()-25*3600e3));
  await run();
  if (fs.existsSync(path.join(WORK,'PAUSED'))) console.log('  paused file:', fs.readFileSync(path.join(WORK,'PAUSED'),'utf8').trim(), 'mtime', fs.statSync(path.join(WORK,'PAUSED')).mtime.toISOString(), 'NOW', new Date(NOW).toISOString(), log.slice(-3));
  ok(!fs.existsSync(path.join(WORK,'PAUSED')), 'reorg pause lifts itself after 24h');

  // 7) held deposit's block is replaced; the tx is re-mined 2 blocks later -> found again, mints once
  NOW += 25*3600*1000; deps2 = 'G'; dep('G');
  for (let i=0;i<5;i++) blk(100);
  blk(100, [{txid:'t7', value:30, addr:'G'}]); for (let i=0;i<6;i++) blk(100); await run();
  const j = chain.findIndex(b=>b.tx.some(t=>t.txid==='t7'));
  chain.splice(j); blk(100); blk(100); blk(100, [{txid:'t7', value:30, addr:'G'}]);
  for (let i=0;i<9;i++) blk(100); await run();
  ok(!minted.some(x=>x[0]==='t7'), 'tx re-mined after a reorg starts confirming again from its new block ('+pend()+')');
  NOW += 7*3600*1000; blk(100); await run(2);
  ok(minted.filter(x=>x[0]==='t7').length===1, '30 XCL mints exactly once after it confirms in the new chain');

  // 8) hashrate leaves for good: cheap blocks only -> fallback after 3x confirmations and 24h
  dep('H'); blk(100, [{txid:'t8', value:40, addr:'H'}]);
  for (let i=0;i<29;i++) blk(0.01); await run();
  ok(!minted.some(x=>x[0]==='t8'), '40 XCL waits on cheap blocks');
  NOW += 24*3600*1000; blk(0.01); await run();
  ok(minted.some(x=>x[0]==='t8'), '40 XCL mints after 30 cheap blocks and 24h, so nothing waits forever');

  // 6) big deposit tiers
  ok(S.requiredConfs(4000n*100000000n)===240 && S.requiredConfs(50000n*100000000n)===1440, 'tiers: 4,000 XCL -> 240 confs, 50,000 XCL -> 1,440 confs, no approval');
  console.log(fails ? fails+' FAILED' : 'ALL PASSED');
})().catch(e=>{console.error(e); process.exit(1)});
