# XCL -> wXCL bridge relayer safeguards

Installed in /opt/chaos-snail-backend on xclnode (pm2: chaossnail-scanner).
Everything below is automatic. No deposit ever needs manual approval.

## Confirmations by size

| Deposit | Minted after |
|---|---|
| up to 100 XCL | 10 confirmations (~10 min) |
| 100 - 1,000 XCL | 60 confirmations (~1 hour) |
| 1,000 - 5,000 XCL | 240 confirmations (~4 hours) |
| over 5,000 XCL | 1,440 confirmations (~1 day) |

## Confirmations must carry real work

A block made easy by stall protection (after a big miner leaves) counts only for the work in it.
Confirmations are measured against the median difficulty of the 90 blocks before the deposit,
so a miner who withholds hashrate can't confirm a deposit with cheap blocks.
If hashrate never comes back, a deposit still mints after 3x its confirmations and 24 hours.

## Daily cap with a queue

At most 2,000 XCL is minted in any rolling 24 hours. Extra deposits wait in order (oldest first)
and mint as room frees up. A single deposit bigger than the cap mints when nothing else was minted
in the last 24 hours.

## Reorg protection

- A reorg of 3+ blocks stops minting for 6 hours (cooldown), then it resumes by itself.
- A held deposit whose block is replaced is dropped and found again if it was re-mined; it starts
  confirming from its new block. Nothing is lost and nothing mints twice.
- If a reorg removes an already-minted deposit, the bridge pauses (the monitor alerts on Telegram)
  and resumes by itself after 24 hours.

## Settings and tools

Change the numbers in bridge-limits.json; no restart needed.

    node approve.js              # list waiting deposits and why they wait
    node approve.js --pause      # emergency stop (stays until --unpause)
    node approve.js --unpause
    node approve.js TXID:VOUT    # optional: let one waiting deposit skip the rules
    node test-safeguards.js .    # simulation tests, touches nothing real
