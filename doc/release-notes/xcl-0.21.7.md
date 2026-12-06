## XCL Core 0.21.7: stall protection

**Every node and mining pool must run 0.21.7 before block 15,000.** Wallets on 0.21.6 keep working until the first long gap between blocks, then stop following the chain until they are updated.

### Consensus change
- **Stall protection** (from block 15,000, together with per-block difficulty). If a block arrives more than 30 minutes after the previous one, its difficulty is halved, and halved again for every further 5 minutes, but never below the minimum difficulty. LWMA then sees the easier blocks and settles at the hashrate that is actually left.
  - Why: once large scrypt ASICs mine XCL, difficulty climbs to match them. If they leave all at once, the miners left behind could need weeks to find the next block. With this rule, the chain keeps moving within about 1 to 2 hours in the worst case and returns to normal block times within a day.
  - Normal blocks (anything under 30 minutes apart) are not affected.
  - A miner cannot fake a long gap: block timestamps may be at most 10 minutes in the future, and peers can shift a node's clock by at most 5 minutes (both since 0.21.6).

### Mining
- `getblocktemplate` recalculates difficulty for the current time, so pools hand out the easier target as soon as a gap passes 30 minutes.

### Downloads
- **Windows:** `projectxcl-0.21.7-win64-setup.exe` or `.zip`
- **macOS:** Apple Silicon (`arm64`) and Intel (`x86_64`) `.dmg`, macOS 15 or newer
- **Linux x86_64:** `.tar.gz` (Ubuntu 18.04 and newer)

### Upgrading
Run `projectxcl-cli stop` (or quit the wallet), install the new version over the old one, and start it again. Wallets and config are untouched.
