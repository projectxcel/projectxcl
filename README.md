XCL Core (Project Excelsior)
============================

[![Release builds](https://github.com/projectxcel/projectxcl/actions/workflows/release-builds.yml/badge.svg)](https://github.com/projectxcel/projectxcl/actions/workflows/release-builds.yml)
[![Latest release](https://img.shields.io/github/v/release/projectxcel/projectxcl)](https://github.com/projectxcel/projectxcl/releases/latest)

XCL is a scrypt proof-of-work cryptocurrency with 1-minute blocks, based on
Litecoin Core. This repository is **XCL Core**, the full node and desktop wallet.
Anyone can run it, mine with it, or build on it.

**Website:** [projectxcl.com](https://projectxcl.com) ·
**Start here:** [new to XCL?](https://projectxcl.com/?page_id=138) ·
**Explorer:** [explorer.projectxcl.com](https://explorer.projectxcl.com)

Download
--------

Get the latest XCL Core for Windows, macOS 15 or later (Apple Silicon and Intel) and Linux from
[Releases](https://github.com/projectxcel/projectxcl/releases/latest).

- **Android:** [XCL Wallet](https://github.com/projectxcel/androidwallet/releases), open source
- **Release notes:** [doc/release-notes](doc/release-notes)

Network facts
-------------

| | |
|---|---|
| Algorithm | Scrypt proof-of-work |
| Block time | 1 minute |
| Difficulty | LWMA-1, adjusted every block (90-block window) from block 15,000 |
| Stall protection | From block 15,000: if no block is found for 30 minutes, difficulty halves, then halves again every 5 minutes, so the chain keeps moving if a large miner leaves |
| Block reward | 50 XCL, halving every 2,102,400 blocks (about 4 years) |
| Max supply | About 210.24 million XCL |
| Coinbase maturity | 100 blocks |
| Addresses | `xcl1…` (bech32, recommended) and `X…` (legacy) |
| Ports | P2P 9888, RPC 9332 |
| DNS seed | `seed.projectxcl.com` |
| Network magic | `c7 c8 c5 ad` |
| Genesis hash | `94e01e42b72f879cb8db253ce2d74b749c338e73e428aff2bf6dd75db6ddf316` |
| Mainnet launch | April 8, 2025 |

XCL had public test networks in 2021 and 2022 ("V1"). Those were tests only:
their coins have no value and don't work on this chain, and current nodes reject them.

Mining
------

- **Public pool:** [pool.projectxcl.com](https://pool.projectxcl.com), with 0% fee and PPLNS payouts from 1 XCL
  - CPU/GPU: `stratum+tcp://pool.projectxcl.com:3333`
  - Scrypt ASICs: `stratum+tcp://pool.projectxcl.com:3334`
  - Username: your XCL address (add `.workername` if you like). Password: `x`
  - Example: `cpuminer -a scrypt -o stratum+tcp://pool.projectxcl.com:3333 -u YOUR_ADDRESS.rig1 -p x`
- **Solo mining:** run XCL Core with `server=1` and point your miner at its RPC port, or use the built-in `generatetoaddress`.
- Running another public pool earns a bounty. More pools make the network stronger.

The XCL ecosystem
-----------------

| Service | What it does |
|---|---|
| [Faucet](https://faucet.projectxcl.com) | 2 free XCL a day to try things out |
| Tip bots | [@XCLTIPBOT](https://t.me/XCLTIPBOT) on Telegram and XCL Tip Bot on [Discord](https://discord.gg/yc9zTTuB73) |
| [Pay with XCL](https://pay.projectxcl.com) | Invoices and webhooks so any website can accept XCL |
| [Transparency](https://community.projectxcl.com) | Every large holder, the bridge reserve, the community wallet and every bonus payment, live |
| [ChaosSnail](https://chaossnail.com) | An EVM Layer 2 with a 1:1 bridge for XCL. Bridged XCL is **wXCL**, contract `0xe0Bc89DD2236a8705CDb4D625961c498b0802AF0`; no other token is wXCL |

The code for the pool, faucet, tip bots, payments, transparency page and monitoring
is in [contrib/xcl-ops](contrib/xcl-ops).

Building from source
--------------------

XCL Core builds the same way as Litecoin Core 0.21:

- Linux: [doc/build-unix.md](doc/build-unix.md)
- macOS: [doc/build-osx.md](doc/build-osx.md)
- Windows: [doc/build-windows.md](doc/build-windows.md)
- FreeBSD, NetBSD, OpenBSD: see the other `doc/build-*.md` files

Quick version on Ubuntu or Debian, once dependencies are installed:

```
./autogen.sh
./configure
make -j"$(nproc)"
make check   # unit tests
```

Official releases are built by GitHub Actions ([.github/workflows](.github/workflows)).

Contributing
------------

- Bugs and ideas: [open an issue](https://github.com/projectxcel/projectxcl/issues). Useful bug reports can earn a bounty.
- Code: pull requests against `master` are welcome. Please test changes, and add or update unit tests (`src/test`) and functional tests (`test/functional`) where they apply. Consensus changes need discussion in an issue first.
- Paid work: the [bounty board](https://community.projectxcl.com/#bounties) pays for nodes, pools, guides, translations and bug reports.

Community and safety
--------------------

[Telegram](https://t.me/projectxcl) · [Discord](https://discord.gg/yc9zTTuB73) ·
[X (@ProjectXCL)](https://x.com/ProjectXCL) · Developer: @Projectxcldev on Telegram

No one from XCL will ever message you first or ask for your recovery phrase.
Only download wallets from this GitHub organization or links on projectxcl.com.

XCL is an experimental community project with no promise of value.

License
-------

XCL Core is released under the MIT license. See [COPYING](COPYING) or
https://opensource.org/licenses/MIT. It is based on Litecoin Core and Bitcoin Core,
and keeps their copyright notices.
