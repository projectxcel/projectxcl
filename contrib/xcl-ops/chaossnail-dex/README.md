# ChaosSwap (dex.chaossnail.com) bridge wind-down

Live files: /var/www/dex on the ChaosSnail droplet.

- `index.html`: main ChaosSwap page with the Bridge tab turned into "Unwrap wXCL" (deposit tab, deposit address field and copy button removed; paused-deposits notice added; script bumped to bridge.js?v=2).
- `bridge.js`: unwrap-only (wXCL → XCL via burnToXCL). No longer calls api.projectxcl.com/v1/deposit-address.
- `patch_index.py`: applies the same edits to /var/www/dex/beta/index.html.
