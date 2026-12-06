#!/usr/bin/env python3
"""Early-miner bonus: pays each pool miner an extra share of what the pool paid them
in the previous week, from the community wallet. Weeks are counted from the program
start; each week is paid once and recorded in the public ledger.

  bonus.py               pay every finished, unpaid week
  bonus.py --dry-run     show what would be paid, pay nothing
  bonus.py --start-now   start the 90-day program today (00:00 UTC); use on launch day

Until it is started, config.json has "start": null and nothing is paid.
"""
import datetime as dt, json, sys
from common import HOME, DATA, rpc, load, psql, append_ledger

DRY = '--dry-run' in sys.argv
cfg = load(HOME + '/config.json', {})
b = cfg['bonus']
if '--start-now' in sys.argv:
    if b.get('start'):
        sys.exit('Already started on %s' % b['start'])
    b['start'] = dt.datetime.now(dt.timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0).isoformat()
    with open(HOME + '/config.json', 'w') as f:
        json.dump(cfg, f, indent=2)
    print('Early-miner bonus starts %s and runs %d days.' % (b['start'], b['days']))
    sys.exit(0)
if not b.get('start'):
    print('Early-miner bonus not started yet (run bonus.py --start-now on launch day).')
    sys.exit(0)
exclude = set(cfg.get('exclude', []))
start = dt.datetime.fromisoformat(b['start'])
end = start + dt.timedelta(days=b['days'])
now = dt.datetime.now(dt.timezone.utc)
done = {e['week'] for e in load(DATA + '/ledger.json', {'entries': []})['entries'] if e['type'] == 'miner-bonus'}

wk = 0
while True:
    ws = start + dt.timedelta(days=7 * wk)
    we = min(ws + dt.timedelta(days=7), end)
    wk += 1
    if ws >= end or we > now:
        break
    key = ws.date().isoformat()
    if key in done:
        continue
    rows = psql("select address, sum(amount) from payments where poolid='xcl' and created >= '%s' and created < '%s' group by address"
                % (ws.isoformat(), we.isoformat()))
    payouts = {}
    for addr, amt in rows:
        if addr in exclude:
            continue
        bonus = round(min(float(amt) * b['rate'], b['capPerAddressPerWeek']), 8)
        if bonus >= b['minPayout']:
            payouts[addr] = bonus
    total = round(sum(payouts.values()), 8)
    print('week %s..%s: %d miners, %.8f XCL' % (ws.date(), we.date(), len(payouts), total))
    if DRY:
        for a, v in sorted(payouts.items(), key=lambda x: -x[1]):
            print('  %s %.8f' % (a, v))
        continue
    txid = None
    if payouts:
        bal = rpc('getbalances', wallet='community')['mine']['trusted']
        if bal < total + 1:
            print('community wallet has %.8f, needs %.8f: not paying this week yet' % (bal, total))
            break
        txid = rpc('sendmany', ['', payouts, 1, 'early-miner bonus week of %s' % key], wallet='community')
    append_ledger({'type': 'miner-bonus', 'week': key, 'from': ws.isoformat(), 'to': we.isoformat(),
                   'total': total, 'payouts': [{'address': a, 'amount': v} for a, v in payouts.items()],
                   'txid': txid, 'paidAt': now.isoformat()})
    print('  paid' if txid else '  nothing to pay', txid or '')
