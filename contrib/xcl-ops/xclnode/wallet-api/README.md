# xcl-wallet-api (bridgecall.projectxcl.com) patches

The mobile wallet reads balances and coins from /v1/balance and /v1/utxos. These used the bridge
wallet (listunspent), so they only knew addresses imported into it. `chainutxo.js` answers for any
address from the UTXO set (scantxoutset) plus the mempool, skipping immature mining rewards.
`patch-utxos.py` switches the two routes to it and turns /v1/watch into a no-op (no more imports
into the bridge wallet). `patch-fee.py` gives /v1/fee a fallback feerate when the chain is too quiet to estimate.

Installed in /opt/xcl-wallet-api on xclnode (pm2: xcl-wallet-api); backups are server.js.bak-*.
