# XCL -> wXCL bridge relayer limits

Installed in /opt/chaos-snail-backend on xclnode (pm2: chaossnail-scanner).

| Deposit | Minted after |
|---|---|
| up to 250 XCL | 6 confirmations |
| 250 - 2,000 XCL | 30 confirmations |
| over 2,000 XCL | your approval |
| beyond 5,000 XCL auto-minted in 24h | your approval |

If a deposit block (held or recently minted) disappears from the chain, the bridge writes a PAUSED file and stops minting.

    node approve.js              # list held deposits / pause status
    node approve.js TXID:VOUT    # approve one (wait ~60 confirmations first for big ones)
    node approve.js --pause | --unpause

Change the numbers in bridge-limits.json; no restart needed.
