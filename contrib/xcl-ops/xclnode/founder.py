#!/usr/bin/env python3
"""Runs hourly on the explorer server. Works out the founder's holdings as every
funded address except those owned by the bridge, the pool and community wallets, and
anyone the pool, faucet or community programs have paid. Publishes
/founder.json (summary) and /founder-addresses.txt (full list) on the explorer."""
import datetime, json, re, subprocess, urllib.request

PUB = '/root/explorer/public/'
NOTE = ('Every address with a balance except the bridge reserve, the pool and community wallets, '
        'and addresses the pool, faucet or community programs have paid. Anyone mining solo '
        'without the pool is also counted here until they show up elsewhere.')

def get(url):
    return json.load(urllib.request.urlopen(url, timeout=30))

exclude = set(get('https://bridgecall.projectxcl.com/reserves.json').get('addresses', []))
exclude |= set(get('https://community.projectxcl.com/data/known-addresses.json').get('addresses', []))

s = open('/root/explorer/settings.json').read()
db = json.loads(re.sub(r'(?m)^\s*//.*$', '', s))['dbsettings']
q = 'db.addresses.find({balance:{$gt:0}},{a_id:1,_id:0}).forEach(function(x){print(x.a_id)})'
out = subprocess.run(['mongo', '--quiet', '-u', db['user'], '-p', db['password'], '--authenticationDatabase', db['database'],
                      db['database'], '--eval', q], stdout=subprocess.PIPE, check=True).stdout.decode()
funded = [a for a in out.split() if a.startswith(('xcl1', 'X'))]
founder = [a for a in funded if a not in exclude]

per = {}
for i in range(0, len(founder), 400):
    chunk = founder[i:i + 400]
    r = json.loads(subprocess.run(['/usr/local/bin/projectxcl-cli', 'scantxoutset', 'start',
                                   json.dumps(['addr(%s)' % a for a in chunk])], stdout=subprocess.PIPE, check=True).stdout.decode())
    for u in r.get('unspents', []):
        a = u['desc'][u['desc'].find('(') + 1:u['desc'].find(')')]
        per[a] = per.get(a, 0) + u['amount']
ranked = sorted(per.items(), key=lambda x: -x[1])
summary = {'updatedAt': datetime.datetime.utcnow().replace(microsecond=0).isoformat() + 'Z', 'total': round(sum(per.values()), 8),
           'count': len(ranked), 'top': [{'address': a, 'balance': round(v, 8)} for a, v in ranked[:25]],
           'fullList': 'https://explorer.projectxcl.com/founder-addresses.txt', 'note': NOTE}
with open(PUB + 'founder.json.tmp', 'w') as f:
    json.dump(summary, f)
with open(PUB + 'founder-addresses.txt.tmp', 'w') as f:
    f.write('\n'.join('%s %.8f' % (a, v) for a, v in ranked) + '\n')
import os
os.replace(PUB + 'founder.json.tmp', PUB + 'founder.json')
os.replace(PUB + 'founder-addresses.txt.tmp', PUB + 'founder-addresses.txt')
