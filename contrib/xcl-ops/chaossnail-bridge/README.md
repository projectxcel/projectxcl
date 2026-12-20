# ChaosSnail bridge controller (Phase 2)

`BridgeController.sol` sits in front of the existing bridge (0xF343…da34) as its owner.
wXCL (0xe0Bc…2AF0) and every pool and wallet balance stay exactly as they are.

| Role | Who | Can do |
|---|---|---|
| owner | offline wallet held by the project (never on a server) | change limits and roles, unpause, hand the bridge to a new owner |
| minter | relayer key on xclnode | mint, only within the limits, only while not paused |
| guardian | separate key | pause (cannot unpause) |

Limits are enforced on-chain: `maxPerMint` and `maxPerDay` (UTC day). A stolen relayer key can
mint at most what is left of one day's limit, and the guardian can pause it.

## Tests
- `node ganache-copy.js <snapdir>` runs `fork-test.js` (25 checks) on a local chain holding
  byte-for-byte copies of the live bridge and wXCL bytecode and storage.
- `xclnode/bridge/test-controller-mode.js` checks the mint scanner in controller mode.

## Go-live (xclnode, /opt/chaos-snail-backend)
1. `node release-tools.js --pause` and `node approve.js --pause` (no mints or releases during the switch).
2. `node go-live.js deploy <OWNER> <GUARDIAN> 25000 25000` → note CONTROLLER.
3. `node go-live.js check <CONTROLLER>` must print OK.
4. `.env`: `MINT_CONTROLLER=<CONTROLLER>`, `MINT_CALLERS=<CONTROLLER>`; restart chaossnail-scanner and chaossnail-burn-scanner.
5. `node go-live.js handover <CONTROLLER> --yes`.
6. Check again, then unpause both. First mint goes through the controller.
7. Verify the source on explorer.chaossnail.com (solc 0.8.24, paris, optimizer 200 runs).

Rollback before step 5: remove MINT_CONTROLLER and restart. After step 5 the owner wallet calls
`handOverBridge(<new owner>)`.
