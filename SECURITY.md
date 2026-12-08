# Security Policy

Thank you for helping keep XCL and its users safe.

## Reporting a vulnerability

**Please don't report security problems in public issues, Telegram groups or Discord channels.**

Report privately in one of these ways:

1. **GitHub (preferred):** open the [Security tab](https://github.com/projectxcel/projectxcl/security) of this repository and click **Report a vulnerability**. Only the maintainers can see the report.
2. **Telegram:** message **@Projectxcldev** directly. Say you have a security report, without the details, and we'll agree on a private way to share them.

Please include:

- What is affected (component, version, URL or contract address)
- What an attacker could do, and what it would take
- Steps to reproduce, or a proof of concept
- Your XCL address if you'd like a bounty

We aim to acknowledge a report within 3 days and to keep you updated until it's fixed. Please give us a reasonable time to release a fix before you publish anything. We're happy to credit you when the fix is announced.

## Scope

In scope:

- **XCL Core** (this repository): consensus, P2P, RPC, wallet
- **XCL Wallet for Android** ([projectxcel/androidwallet](https://github.com/projectxcel/androidwallet))
- **Project services:** the mining pool, faucet, Telegram and Discord tip bots, Pay with XCL, the transparency page, the explorer and the bridge API (code in [contrib/xcl-ops](contrib/xcl-ops))
- **The XCL ⇄ wXCL bridge** and its contracts on ChaosSnail, including the wXCL token `0xe0Bc89DD2236a8705CDb4D625961c498b0802AF0`
- **Websites** on projectxcl.com and its subdomains, projectxcel.com and projectxcl.ai

Out of scope:

- A miner with more hashrate than the rest of the network (a 51% attack). This is a known risk for a small chain, and growing the number of independent miners is how it's addressed.
- Denial of service by sheer traffic volume, spam, or rate-limit tuning
- Social engineering of the team or users, phishing sites, and fake accounts (please still tell us about impersonators)
- Problems that only exist in Litecoin Core or Bitcoin Core and that XCL hasn't changed. Report those upstream as well.
- Old test networks ("V1") and the old ProjectExcelsior (XCL-TEST) test token on ChaosSnail

## Testing rules

- Use your own wallets and small amounts, or a local regtest network (`-regtest`).
- Don't access, move or freeze other people's funds or data, and stop as soon as you've shown the problem.
- Don't degrade the public services for other users.

Research done in good faith under these rules is welcome, and we won't take action against you for it.

## Rewards

Valid security reports can earn a bounty in XCL from the community wallet. The amount depends on the severity and the quality of the report. Every bounty payment is recorded in the public ledger at [community.projectxcl.com](https://community.projectxcl.com).

## Supported versions

Security fixes go into the latest XCL Core release. Please upgrade to the [latest release](https://github.com/projectxcel/projectxcl/releases/latest) before reporting, and check that the problem still exists there.
