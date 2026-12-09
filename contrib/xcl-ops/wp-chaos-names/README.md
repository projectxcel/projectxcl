# ChaosSnail Name Service UI (WordPress plugin)

Plugin folder on projectxcl.com: `wp-content/plugins/chaos-snail-names-plugin/`.
Renders the `[chaos_snail_name_service]` shortcode on the ".chaos names" page (page 111), which uses the "XCL Guide" template from `wp-xcl-home`.

- Search works without a wallet; Connect adds/switches MetaMask to ChaosSnail (chain 13371337).
- Register/renew approve the exact wXCL price, then call the name service.
- "Your names" lists the wallet's names from the Blockscout API and lets the owner point each one at an address.

Rules from the contract: 3-32 characters, a-z 0-9 and dashes, no leading/trailing dash.
Prices per year: 3 chars 150 wXCL, 4 chars 50, 5 chars 20, 6 chars 10, 7+ 5 (read live on the page).

Link straight to a search with `?page_id=111&chaos=yourname`.
