## XCL Core 0.21.7.1: no false "unknown new rules" warning

**Optional update. No consensus change.** 0.21.7 and 0.21.7.1 accept exactly the same blocks, so nodes, pools and wallets on 0.21.7 keep working. Update if you'd like the warning gone.

### Fixed
- After block 17,280, XCL Core 0.21.7 shows **"Warning: unknown new rules activated (versionbit 4)"**. Nothing changed on the network.
  - Bit 4 is the old MWEB vote. Blocks before about height 12,000 signalled it, which would have switched MWEB on at block 17,280 under the old rules.
  - Since 0.21.6, MWEB never activates on mainnet, so the node stopped treating bit 4 as a known deployment and counted those old votes as unknown.
  - 0.21.7.1 recognises the retired MWEB bit and no longer warns about it. Warnings for any genuinely unknown bit still work.

### Downloads
- **Windows:** `projectxcl-0.21.7.1-win64-setup.exe` or `.zip`
- **macOS:** Apple Silicon (`arm64`) and Intel (`x86_64`) `.dmg`, macOS 15 or newer
- **Linux x86_64:** `.tar.gz` (Ubuntu 18.04 and newer)

### Upgrading
Run `projectxcl-cli stop` (or quit the wallet), install the new version over the old one, and start it again. Wallets and config are untouched.
