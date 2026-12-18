## XCL Core 0.21.7.2: XCL's own wallet coin type (SLIP-0044 9332)

**Optional update. No consensus change.** Nodes, pools and miners on 0.21.7 or 0.21.7.1 don't need to update.

### Changed
- New descriptor wallets on mainnet now derive keys under XCL's own registered coin type, **9332** ([SLIP-0044](https://github.com/satoshilabs/slips/blob/master/slip-0044.md)), for example `m/84'/9332'/0'`. Earlier versions used Litecoin's coin type, 2.
- This keeps XCL keys separate from Litecoin keys made from the same seed, and matches the XCL Android wallet and the Komodo/Gleec DEX listing.

### Existing wallets
- **Nothing changes for wallets you already have.** A wallet stores its own derivation paths, so wallets created at coin type 2 keep the same addresses and balances after updating.
- Only wallets created with 0.21.7.2 or later use 9332.

### Downloads
- **Windows:** `projectxcl-0.21.7.2-win64-setup.exe` or `.zip`
- **macOS:** Apple Silicon (`arm64`) `.dmg` or `.tar.gz`, macOS 15 or newer
  - **Intel Macs:** no longer built from this release on (Homebrew and GitHub have dropped Intel Mac support). This update is optional, so Intel Mac users can keep using [0.21.7.1](https://github.com/projectxcel/projectxcl/releases/tag/v0.21.7.1).
- **Linux x86_64:** `.tar.gz` (Ubuntu 18.04 and newer)

### Verify your download
This release is signed. Download `SHA256SUMS` and `SHA256SUMS.asc` too, then follow [contrib/keys](https://github.com/projectxcel/projectxcl/tree/master/contrib/keys). Signing key fingerprint: `C379 4D33 9128 9D5E C54D  DB25 B7DF 4E72 2DC2 3C33`.

### Upgrading
Run `projectxcl-cli stop` (or quit the wallet), install the new version over the old one, and start it again. Wallets and config are untouched.
