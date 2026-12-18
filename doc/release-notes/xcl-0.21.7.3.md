## XCL Core 0.21.7.3 (draft): regtest fixes for developers

**Optional update. No consensus change.** Mainnet and testnet are unchanged. Nodes, pools, miners and wallets don't need to update.

### Changed (regtest only)
- **Regtest has its own genesis block at minimum difficulty** (`565d4e30…2e8f`), so developers can generate blocks instantly. It previously shared mainnet's genesis and difficulty, which limited regtest to one block every 2 minutes.
- **MWEB never activates on regtest**, matching mainnet. It previously switched on after a few hundred regtest blocks and broke block creation. Tests can still enable it with `-vbparams=mweb:...`.

Existing regtest data directories must be deleted and started fresh, since the genesis block changed.

These changes let third-party test suites, such as BasicSwap's, run against XCL Core.
