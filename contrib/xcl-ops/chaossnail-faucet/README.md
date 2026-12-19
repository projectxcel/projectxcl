# ChaosSnail gas faucet (faucet.chaossnail.com)

Hands out a small amount of CHAOS so new users can pay gas on ChaosSnail (chain 13371337).
Operated by MemeCoins, LLC.

- `api/` Express server. `POST /api/request {"address"}` sends one drip; `POST /api/gas-drip` is the
  bridge's auto-gas endpoint, allowed only from the bridge server's IP.
- `web/` the static page.
- `docker-compose.yml` runs both. The faucet key goes in `.env` (see `.env.example`); it is not in this repo.

Rate limits: per IP (from nginx's `X-Real-IP`, never `X-Forwarded-For`), per address, and a global daily
cap (`FAUCET_DAILY_CAP`, default 500 drips). Sends are serialized with a locally tracked nonce.
See GHSA-rv9v-cvv2-m6f2 for the Dec 2026 fix.

nginx in front must set `X-Real-IP $remote_addr` and `X-Forwarded-For $remote_addr` for `/api/`.
