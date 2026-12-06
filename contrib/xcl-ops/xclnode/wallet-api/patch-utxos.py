import re,sys
p='/opt/xcl-wallet-api/server.js'; s=open(p).read()
old='await xclRpc("listunspent", [0, 9999999, [address]])'
assert s.count(old)==2, s.count(old)
s=s.replace(old,'await chainUtxo.utxos(address)')
imp='      await xclRpc("importaddress", [address, label, false]);'
assert s.count(imp)==1
s=s.replace(imp,'      // No longer imported into the bridge wallet: balances and UTXOs now come\n      // straight from the chain for any address (see chainutxo.js).\n      void label;')
anchor='// Public (rate-limited): watch-only import'
assert s.count(anchor)==1
s=s.replace(anchor,'const chainUtxo = require("./chainutxo")(xclRpc);\n\n'+anchor)
open(p,'w').write(s); print('patched')
