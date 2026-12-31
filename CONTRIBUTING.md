Contributing to XCL Core
========================

XCL is a small, community-run project, and every kind of help counts: code,
testing, guides, translations, running nodes and pools, and good bug reports.
Useful work can be paid from the [bounty board](https://community.projectxcl.com/#bounties).
Bounties are paid in XCL only, after the work is merged and live. We don't pay in advance, for previews, or in other currencies.

Ways to help
------------

- **Run a node** with the [latest release](https://github.com/projectxcl/projectxcl/releases/latest). More nodes make the network stronger.
- **Mine** on the [public pool](https://pool.projectxcl.com) or solo, or run another public pool.
- **Report bugs** in [Issues](https://github.com/projectxcl/projectxcl/issues). Search first, then include your version, OS and the steps to reproduce. Security problems go to [SECURITY.md](SECURITY.md), not to public issues.
- **Write guides or translations** for miners and new users. Ask in an issue or on Telegram first so work isn't duplicated.
- **Write code** for XCL Core, the [Android wallet](https://github.com/projectxcl/androidwallet), or the project services in [contrib/xcl-ops](contrib/xcl-ops).

Where things live
-----------------

| Path or repo | What it is |
|---|---|
| `src/` | XCL Core: node, wallet, GUI (Litecoin Core 0.21 based) |
| `src/test/`, `test/functional/` | Unit and functional tests |
| `doc/` | Build guides and [release notes](doc/release-notes) |
| `contrib/xcl-ops/` | Pool, faucet, tip bots, payments, transparency page, monitoring |
| [projectxcl/androidwallet](https://github.com/projectxcl/androidwallet) | XCL Wallet for Android (Expo / React Native) |

Getting started
---------------

1. Build XCL Core from source: see [doc/build-unix.md](doc/build-unix.md), [doc/build-osx.md](doc/build-osx.md) or [doc/build-windows.md](doc/build-windows.md).
2. Run the tests: `make check` for unit tests and `test/functional/test_runner.py` for functional tests.
3. Use regtest for experiments: `projectxcld -regtest`. You can mine blocks instantly with `generatetoaddress`, and `-lwmaheight=<n>` moves the LWMA difficulty activation so you can test it locally.

Making a pull request
---------------------

1. Fork the repository and create a branch from `master`.
2. Keep each pull request focused on one change. Small pull requests get reviewed faster.
3. Write clear commit messages: a short summary line (about 50 characters), a blank line, then what changed and why.
4. Add or update tests for what you changed, and make sure `make check` passes.
5. Follow the code style in [doc/developer-notes.md](doc/developer-notes.md). Please don't send style-only or refactor-only changes unless they fix a real problem.
6. In the pull request, explain the motivation, what you tested, and how a reviewer can check it.

Pull requests are reviewed by the maintainer, @Projectxcldev. Please be patient: this is a small team.

Consensus changes
-----------------

Changes to consensus rules (block validity, difficulty, rewards, transaction
rules) can split the network if they're wrong. **Open an issue to discuss a
consensus change before writing the code.** It needs:

- A clear reason the change is needed
- An activation height, so every node switches at the same block
- Unit tests, and a regtest run across the activation height
- Release notes explaining what node operators must do

Changes inherited from Litecoin Core or Bitcoin Core
----------------------------------------------------

XCL Core is based on Litecoin Core 0.21, which is based on Bitcoin Core. If you
find a bug that also exists upstream, please report it to those projects too.
Pull requests that port upstream fixes are welcome; mention the upstream commit
or pull request in the description.

Getting help
------------

- [Telegram](https://t.me/projectxcl) and [Discord](https://discord.gg/yc9zTTuB73) for questions and discussion
- [Issues](https://github.com/projectxcl/projectxcl/issues) for bugs and feature requests

License
-------

By contributing, you agree that your contributions are licensed under the MIT
license that covers this repository ([COPYING](COPYING)).
