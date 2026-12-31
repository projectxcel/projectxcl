#!/usr/bin/env python3
"""Pay a bounty from the community wallet and record it in the public ledger.

  bounty.py ADDRESS AMOUNT "what it was for" [--again]

Refuses to send if the same address was already paid for the same
description in the last 24 hours, unless --again is given.
"""
import datetime as dt, sys
from common import rpc, append_ledger, load, DATA

args = sys.argv[1:]
again = '--again' in args
args = [a for a in args if a != '--again']
if len(args) != 3:
    sys.exit(__doc__)
addr, amount, title = args[0], float(args[1]), args[2]
if not rpc('validateaddress', [addr]).get('isvalid'):
    sys.exit('not a valid XCL address: ' + addr)
if not 0 < amount <= 50000:
    sys.exit('amount out of range')
now = dt.datetime.now(dt.timezone.utc)
for e in load(DATA + '/ledger.json', {'entries': []})['entries']:
    if e.get('type') != 'bounty' or e.get('address') != addr or e.get('title', '').strip().lower() != title.strip().lower():
        continue
    try:
        age = now - dt.datetime.fromisoformat(e['paidAt'])
    except (KeyError, ValueError):
        continue
    if age < dt.timedelta(hours=24) and not again:
        sys.exit('Already paid %s XCL to this address for this %d minutes ago (txid %s).\n'
                 'Not sending. If a second payment is really intended, run again with --again.'
                 % (e.get('amount'), age.total_seconds() // 60, e.get('txid')))
print('Paying %.8f XCL to %s for: %s' % (amount, addr, title))
if input('Type YES to send: ').strip() != 'YES':
    sys.exit('cancelled')
txid = rpc('sendtoaddress', [addr, round(amount, 8), 'bounty: ' + title[:80]], wallet='community')
append_ledger({'type': 'bounty', 'title': title, 'address': addr, 'amount': round(amount, 8), 'txid': txid,
               'paidAt': now.isoformat()})
print('sent', txid)
