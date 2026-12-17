#!/bin/bash
# Enable XCL and LTC (Electrum/SSL) on both KDF test nodes and show addresses + balances.
set -euo pipefail
for role in maker taker; do
  for coin in XCL LTC; do
    servers=$(python3 -c "import json;print(json.dumps([{'url':s['url'],'protocol':s.get('protocol','TCP')} for s in json.load(open('/opt/kdf/electrum-$coin.json')) if s.get('protocol','TCP') in ('SSL','TCP')]))")
    out=$(kdf.sh "$role" electrum "{\"coin\":\"$coin\",\"servers\":$servers,\"mm2\":1}")
    echo "$role $coin: $(echo "$out" | python3 -c "import sys,json
try:
  d=json.loads(sys.stdin.read()); print(d.get('address'), 'balance', d.get('balance'), d.get('error',''))
except Exception as e: print('ERR', e)")"
  done
done
