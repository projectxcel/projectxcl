#!/usr/bin/env python3
"""Writes the public stats JSON for community.projectxcl.com every few minutes."""
import datetime as dt, json, urllib.request
from common import HOME, DATA, rpc, load, save

HALVING = 2102400
out = {'updatedAt': dt.datetime.now(dt.timezone.utc).isoformat()}
h = rpc('getblockcount')
utxo = rpc('gettxoutsetinfo', ['none'], timeout=300)
era = h // HALVING
out['chain'] = {'height': h, 'supply': float(utxo['total_amount']), 'blockReward': 50 / (2 ** era),
                'maxSupply': 210240000, 'nextHalving': (era + 1) * HALVING, 'difficulty': rpc('getdifficulty')}

def wallet(name):
    b = rpc('getbalances', wallet=name)['mine']
    return {'balance': b['trusted'], 'pending': b['untrusted_pending'], 'immature': b['immature']}

addr = lambda f: open('/root/pool-secrets/%s.address' % f).read().strip()
out['community'] = dict(wallet('community'), address=addr('community'))
out['pool'] = dict(wallet('pool'), address=addr('pool'))
try:
    out['capsule'] = dict(wallet('capsule'), address=addr('capsule'))  # pays the 2027 time capsule sealing fee
except Exception:
    out['capsule'] = None

# Addresses that are not the founder's: pool and community wallets, and everyone the
# pool, faucet or community programs have paid. The explorer server uses this list
# to work out the founder's holdings.
known = set()
for w in ('pool', 'community', 'capsule'):
    known |= {r['address'] for r in rpc('listreceivedbyaddress', [0, True], wallet=w)}
    for g in rpc('listaddressgroupings', wallet=w):
        known |= {e[0] for e in g}
from common import psql
known |= {r[0] for r in psql("select distinct address from payments where poolid='xcl'")}
known |= set(load('/root/faucet/data/state.json', {}).get('everPaid', []))
for e in load(DATA + '/ledger.json', {'entries': []})['entries']:
    known |= {p['address'] for p in e.get('payouts', [])}
    if e.get('address'):
        known.add(e['address'])
cfg = load(HOME + '/config.json', {})
known |= set(cfg.get('notTeam', []))  # confirmed non-team addresses (e.g. solo miners, DEX counterparties)
known -= set(cfg.get('exclude', []))  # founder's own addresses stay founder
save(DATA + '/known-addresses.json', {'updatedAt': out['updatedAt'], 'addresses': sorted(known)})
try:
    out['founder'] = json.load(urllib.request.urlopen('https://explorer.projectxcl.com/founder.json', timeout=20))
except Exception as e:
    out['founder'] = None

try:
    out['bridge'] = json.load(urllib.request.urlopen('https://bridgecall.projectxcl.com/reserves.json', timeout=20))
except Exception as e:
    out['bridge'] = {'error': str(e)[:120]}

try:
    import sqlite3
    tdb = sqlite3.connect('file:/root/tipbot/data/tipbot.db?mode=ro', uri=True)
    owed = (tdb.execute('SELECT COALESCE(SUM(balance),0) FROM accounts').fetchone()[0]) / 1e8
    users = tdb.execute('SELECT COUNT(*) FROM accounts').fetchone()[0]
    out['tipbot'] = {'owed': owed, 'held': wallet('tipbot')['balance'], 'pending': wallet('tipbot')['pending'], 'users': users}
except Exception as e:
    out['tipbot'] = {'error': str(e)[:100]}

fs = load('/root/faucet/data/state.json', {})
out['faucet'] = {'totalPaid': fs.get('totalPaid', 0), 'claims': fs.get('claims', 0)}
led = load(DATA + '/ledger.json', {'entries': []})['entries']
out['programs'] = {
    'minerBonusPaid': round(sum(e['total'] for e in led if e['type'] == 'miner-bonus'), 8),
    'bountiesPaid': round(sum(e['amount'] for e in led if e['type'] == 'bounty'), 8),
    'bonus': load(HOME + '/config.json', {}).get('bonus', {}),
}
save(DATA + '/stats.json', out)
