#!/usr/bin/env python3
"""Credits confirmed tip-bot deposits every minute (one process, so no double credits), and settles
withdrawals whose send had an unknown outcome."""
import time, traceback
import tipcore

c = tipcore.db()
while True:
    try:
        for acct, sats, txid in tipcore.scan_deposits(c):
            print('credited', acct, tipcore.fmt(sats), txid, flush=True)
        paid, refunded = tipcore.resolve_withdrawals(c)
        if paid or refunded:
            print('withdrawals settled: %d sent, %d refunded' % (paid, refunded), flush=True)
    except Exception:
        traceback.print_exc()
    time.sleep(60)
