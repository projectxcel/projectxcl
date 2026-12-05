#!/usr/bin/env python3
"""Credits confirmed tip-bot deposits every minute (one process, so no double credits)."""
import time, traceback
import tipcore

c = tipcore.db()
while True:
    try:
        for acct, sats, txid in tipcore.scan_deposits(c):
            print('credited', acct, tipcore.fmt(sats), txid, flush=True)
    except Exception:
        traceback.print_exc()
    time.sleep(60)
