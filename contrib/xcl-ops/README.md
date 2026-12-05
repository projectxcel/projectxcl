# XCL operations

Scripts and pages that run the public XCL services. No secrets live here; passwords
and wallet files stay on the servers.

| Path | Runs on | What it does |
|---|---|---|
| `1-node.sh`, `2-db.sh`, `3-miningcore.sh`, `web-pool-index.html`, `nginx-pool.conf` | pool server | XCL node, Miningcore pool, pool.projectxcl.com |
| `community/` | pool server | Early-miner bonus (`bonus.py`, weekly), bounty payments (`bounty.py`), public stats (`stats.py`, every 5 min) |
| `faucet/` | pool server | faucet.projectxcl.com backend (proof-of-work, per-address/IP limits, daily budget) |
| `web-community/`, `web-faucet/` | pool server | community.projectxcl.com and faucet.projectxcl.com |
| `xclnode/reserves.py` | bridge node | Publishes bridge XCL reserve vs wXCL supply at bridgecall.projectxcl.com/reserves.json |
| `xclnode/founder.py` | explorer server | Publishes founder holdings at explorer.projectxcl.com/founder.json |
| `tipbot/` | pool server | XCL tip bot for Discord and Telegram (shared ledger in `tipcore.py`, deposit scanner, `tipbot` wallet) |
| `pay/`, `web-pay/` | pool server | pay.projectxcl.com: XCL invoices with per-invoice addresses, API and signed webhooks (`payments` wallet) |
