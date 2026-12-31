# Legal text for the Project XCL, LLC switch (staged, not live)

Staged December 31, 2026 from legal's website handoff. **Nothing here goes live until the intercompany agreement between MemeCoins, LLC and Project XCL, LLC is signed.**

## What's staged on this branch

| Where | Change |
| --- | --- |
| projectxcl.com shared footer (`wp-xcl-home`) | New operator line with Terms, Privacy and Contact. Pages 86, 147 and 149 (unwrap and tip bot wind-down) keep the MemeCoins footer |
| projectxcl.com Pay with XCL guide (`kb_content.py`) | Self-hosted note |
| pool, community, faucet (English, Spanish, Chinese) | Operator line, translated for Spanish and Chinese |
| pay.projectxcl.com (`web-pay`) | Operator line on both pages, self-hosted note on the main page |
| projectxcl.ai (`wp-xcl-ai/home-body.html`) | Operator line with Terms, Privacy and Contact |
| Time capsule (`capsule/web`) | Operator line |
| projectxcel.com (`projectxcel-theme`) | Operator line in the footer, and 301 redirects from the 2023 legal pages to the current Terms and Privacy |
| Terms and Disclaimer, page 123 | `terms.md` / `terms.html`, with the "Who runs Project XCL" paragraph at the top |
| Privacy Policy, page 3 | `privacy.md` / `privacy.html` |
| explorer.projectxcl.com | `explorer-footer.md` (the explorer's templates live on its server) |

## Changes from legal's draft

- Privacy: added an XCL Wallet for Android row (it contacts the explorer, the address checker, the ChaosSnail RPC and the MemeCoins bridge service).
- Privacy: pool share records with IPs kept about a day; hashrate stats and payments kept and shown publicly.
- Privacy: faucet requests are also written to the server log; recent claims are public.
- Privacy: Ask XCL questions aren't stored; only a daily per-user count is kept.
- Privacy: careers applications kept one year, for Project XCL, LLC.
- Privacy: logs "kept for up to 30 days". This needs a server setting first (below).

## Before publishing

1. Agreement signed (Jason confirms).
2. projectxcl.ai explanations: checked December 31, 2026. The site's must-use plugin forwards the request to the xcl-ai service on xclnode (`/opt/xcl-ai/server.js`, behind bridgecall.projectxcl.com), which calls OpenAI's API. Neither stores requests; the visitor's IP stays with the projectxcl.ai web server. This service and the snapshot run on xclnode, the same droplet as the MemeCoins bridge, and will stay there (Jason, December 31, 2026). When the bridge is retired, retire only the bridge services, not the droplet.
3. Create the legal@projectxcl.com mailbox (Jason confirmed it should be used).
4. Set log retention to match the text: `MaxRetentionSec=30day` in journald on xcl-pool (journals currently go back to December 5, 2026) and the other droplets.
5. Texas attorney review of the Terms and Privacy (Jason: yes).
6. Replace `[publish date]` with the go-live date; recheck pool fee, minimum payout, faucet amount and bonus terms.
7. Update the Careers page (page 211) so roles are with Project XCL, LLC.

Internal records of the December 20, 2026 Terms and Privacy are on xcl-pool in `/root/legal-archive` (not published).
