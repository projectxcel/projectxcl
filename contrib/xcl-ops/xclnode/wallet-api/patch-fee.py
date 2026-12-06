p='/opt/xcl-wallet-api/server.js'; s=open(p).read()
old='    const r = await xclRpc("estimatesmartfee", [confTarget]);\n    res.json(Object.assign({ confTarget: confTarget }, r || {}));'
assert s.count(old)==1, 'anchor'
new='''    const r = (await xclRpc("estimatesmartfee", [confTarget])) || {};
    if (!r.feerate) {
      // Quiet chain: not enough blocks with fees to estimate. Use twice the node's minimum relay fee.
      const m = await xclRpc("getmempoolinfo", []);
      r.feerate = Math.max(Number(m.mempoolminfee || 0), 0.00001) * 2;
      r.fallback = true;
      delete r.errors;
    }
    res.json(Object.assign({ confTarget: confTarget }, r));'''
s=s.replace(old,new); open(p,'w').write(s); print('fee patched')
