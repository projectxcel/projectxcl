#!/usr/bin/env python3
"""Publishes the bridge reserve for community.projectxcl.com: XCL held by the
bridge wallet and wXCL in circulation on ChaosSnail. Runs from cron every 5 min."""
import datetime, json, os, subprocess, urllib.request

WXCL = '0xe0Bc89DD2236a8705CDb4D625961c498b0802AF0'
OUT = '/var/www/reserves/reserves.json'

def cli(*args):
    out = subprocess.run(['/usr/local/bin/projectxcl-cli', '-rpcwallet=bridge-deposits'] + list(args),
                         stdout=subprocess.PIPE, check=True).stdout
    return json.loads(out.decode())

xcl = cli('getbalances')['mine']['trusted']
# Addresses the bridge wallet owns (keys held), excluding watch-only imports.
cand = {r['address'] for r in cli('listreceivedbyaddress', '0', 'true')}
for group in cli('listaddressgroupings'):
    cand |= {e[0] for e in group}
owned = {a for a in cand if cli('getaddressinfo', a).get('ismine')}
req = urllib.request.Request('https://rpc.chaossnail.com', headers={'Content-Type': 'application/json'},
                             data=json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': 'eth_call',
                                              'params': [{'to': WXCL, 'data': '0x18160ddd'}, 'latest']}).encode())
wxcl = int(json.load(urllib.request.urlopen(req, timeout=20))['result'], 16) / 1e18
os.makedirs(os.path.dirname(OUT), exist_ok=True)
tmp = OUT + '.tmp'
with open(tmp, 'w') as f:
    json.dump({'xcl': round(xcl, 8), 'wxcl': round(wxcl, 8), 'wxclContract': WXCL, 'addresses': sorted(owned),
               'updatedAt': datetime.datetime.utcnow().replace(microsecond=0).isoformat() + 'Z'}, f)
os.replace(tmp, OUT)
