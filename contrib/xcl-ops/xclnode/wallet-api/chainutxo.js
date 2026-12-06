// Address lookups straight from the chain (UTXO set + mempool) for ANY address,
// so the mobile wallet sees coins at addresses the bridge wallet doesn't know.
module.exports = function (xclRpc) {
  let queue = Promise.resolve();
  const cache = new Map();
  const TTL_MS = 5000;
  const coinbaseTx = new Map(); // height -> coinbase txid

  function serial(fn) {
    const p = queue.then(fn, fn);
    queue = p.catch(function () {});
    return p;
  }

  async function scanOnce(address) {
    for (let i = 0; ; i++) {
      try {
        return await xclRpc("scantxoutset", ["start", ["addr(" + address + ")"]]);
      } catch (e) {
        if (i < 10 && /in progress/i.test((e && e.message) || "")) { await new Promise(function (s) { setTimeout(s, 300); }); continue; }
        throw e;
      }
    }
  }

  async function isCoinbase(txid, height) {
    if (!coinbaseTx.has(height)) {
      const hash = await xclRpc("getblockhash", [height]);
      const blk = await xclRpc("getblock", [hash, 1]);
      coinbaseTx.set(height, blk.tx[0]);
      if (coinbaseTx.size > 20000) coinbaseTx.clear();
    }
    return coinbaseTx.get(height) === txid;
  }

  async function lookup(address) {
    const r = await scanOnce(address);
    const tip = r.height;
    const spent = new Set();
    const incoming = [];
    const mem = (await xclRpc("getrawmempool", [false])) || [];
    for (const txid of mem.slice(0, 1000)) {
      let tx;
      try { tx = await xclRpc("getrawtransaction", [txid, true]); } catch (e) { continue; }
      for (const vin of tx.vin || []) if (vin.txid) spent.add(vin.txid + ":" + vin.vout);
      for (const o of tx.vout || []) {
        const sp = o.scriptPubKey || {};
        const addrs = sp.addresses || (sp.address ? [sp.address] : []);
        if (addrs.indexOf(address) >= 0) incoming.push({ txid: txid, vout: o.n, amount: o.value, confirmations: 0, scriptPubKey: sp.hex, address: address, spendable: true });
      }
    }
    const out = [];
    for (const u of r.unspents || []) {
      if (spent.has(u.txid + ":" + u.vout)) continue;
      const conf = tip - u.height + 1;
      if (conf < 100 && (await isCoinbase(u.txid, u.height))) continue; // immature mining reward
      out.push({ txid: u.txid, vout: u.vout, amount: u.amount, confirmations: conf, scriptPubKey: u.scriptPubKey, address: address, spendable: true });
    }
    for (const u of incoming) if (!spent.has(u.txid + ":" + u.vout)) out.push(u);
    return out;
  }

  async function utxos(address) {
    const hit = cache.get(address);
    if (hit && Date.now() - hit.at < TTL_MS) return hit.data;
    const data = await serial(function () { return lookup(address); });
    if (cache.size > 5000) cache.clear();
    cache.set(address, { at: Date.now(), data: data });
    return data;
  }

  return { utxos: utxos };
};
