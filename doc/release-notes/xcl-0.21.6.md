## XCL Core 0.21.6: network upgrade

**Every node must run 0.21.6 before block 15,000.**

### Consensus changes
- **Difficulty adjusts every block** from block 15,000 (LWMA, 90-block window, 60-second target). Previously difficulty adjusted only every 1,440 blocks, which let one large miner take every block, or stall the chain on leaving.
- **MWEB is turned off.** It was set to switch on at block 17,280, and it carries the MWEB validation bugs Litecoin patched during 2026. No XCL block has used MWEB, so nothing changes for existing coins. MWEB can return later as its own upgrade.
- **Tighter timestamp limits:** blocks may be at most 10 minutes in the future (was 2 hours).

### Network
- New nodes find peers through `seed.projectxcl.com` and built-in XCL seed nodes (the old list was left over from Litecoin and used the wrong port).
- Checkpoints at blocks 1,000, 6,000 and 12,000.

### Mining
- `getblocktemplate` now accepts `{"rules": ["segwit"]}`, so standard Litecoin and Bitcoin pool software works without changes.

### Downloads
- **Windows:** `projectxcl-0.21.6-win64-setup.exe` or `.zip`
- **Linux x86_64:** `.tar.gz` (Ubuntu 18.04 and newer)
- **Docker:** `ghcr.io/projectxcel/projectxcl`

### Upgrading
Run `projectxcl-cli stop`, install the new version over the old one, and start it again. Wallets and config are untouched.
