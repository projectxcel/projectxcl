#!/usr/bin/env python3
"""Pay a bounty from the community wallet and record it in the public ledger.

  bounty.py ADDRESS AMOUNT "what it was for"
"""
import datetime as dt, sys
from common import rpc, append_ledger

if len(sys.argv) != 4:
    sys.exit(__doc__)
addr, amount, title = sys.argv[1], float(sys.argv[2]), sys.argv[3]
if not rpc('validateaddress', [addr]).get('isvalid'):
    sys.exit('not a valid XCL address: ' + addr)
if not 0 < amount <= 50000:
    sys.exit('amount out of range')
print('Paying %.8f XCL to %s for: %s' % (amount, addr, title))
if input('Type YES to send: ').strip() != 'YES':
    sys.exit('cancelled')
txid = rpc('sendtoaddress', [addr, round(amount, 8), 'bounty: ' + title[:80]], wallet='community')
append_ledger({'type': 'bounty', 'title': title, 'address': addr, 'amount': round(amount, 8), 'txid': txid,
               'paidAt': dt.datetime.now(dt.timezone.utc).isoformat()})
print('sent', txid)
