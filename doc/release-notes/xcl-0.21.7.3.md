## XCL Core 0.21.7.3: regtest fixes for developers

**Optional update. No consensus change.** Mainnet and testnet are unchanged. Nodes, pools, miners and wallets don't need to update.

### Changed (regtest only)
- **Regtest has its own genesis block at minimum difficulty** (`565d4e30…2e8f`), so developers can generate blocks instantly. It previously shared mainnet's genesis and difficulty, which limited regtest to one block every 2 minutes.
- **MWEB never activates on regtest**, matching mainnet. It previously switched on after a few hundred regtest blocks and broke block creation. Tests can still enable it with `-vbparams=mweb:...`.

Existing regtest data directories must be deleted and started fresh, since the genesis block changed.

These changes let third-party test suites, such as BasicSwap's, run against XCL Core.

### Downloads
- **Windows:** `projectxcl-0.21.7.3-win64-setup.exe` or `.zip`
- **macOS:** Apple Silicon (`arm64`) `.dmg` or `.tar.gz`, macOS 15 or newer (Intel Macs: use 0.21.7.1)
- **Linux x86_64:** `.tar.gz` (Ubuntu 18.04 and newer)

### Verify your download
This release is signed. Download `SHA256SUMS` and `SHA256SUMS.asc` too, then follow [contrib/keys](https://github.com/projectxcel/projectxcl/tree/master/contrib/keys). Signing key fingerprint: `C379 4D33 9128 9D5E C54D  DB25 B7DF 4E72 2DC2 3C33`.

### Upgrading
Run `projectxcl-cli stop` (or quit the wallet), install the new version over the old one, and start it again. Wallets and config are untouched.
