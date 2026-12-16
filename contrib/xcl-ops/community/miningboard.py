#!/usr/bin/env python3
"""Publish pool stats in MiningBoard's format (miningboard-pool-v1).

Reads the local Miningcore API and writes two static JSON files that nginx
serves from the pool site:

  https://pool.projectxcl.com/miningboard/xcl.json    per-coin stats
  https://pool.projectxcl.com/miningboard/index.json  pool index

Run from cron every 5 minutes:
  */5 * * * * cd /root/community && /usr/bin/python3 miningboard.py >> /root/community/miningboard.log 2>&1
"""
import json
import os
import sys
import tempfile
import urllib.request
from datetime import datetime, timedelta, timezone

API = "http://127.0.0.1:4000/api/pools/xcl"
OUT_DIR = os.environ.get("MB_OUT_DIR", "/var/www/pool/miningboard")
BASE_URL = "https://pool.projectxcl.com/miningboard"
BLOCK_REWARD = 50
BLOCK_TIME = 60


def get(url):
    with urllib.request.urlopen(url, timeout=20) as r:
        return json.load(r)


def iso(ts):
    if not ts:
        return None
    dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), suffix=".tmp")
    with os.fdopen(fd, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    os.chmod(tmp, 0o644)
    os.replace(tmp, path)


def main():
    p = get(API)["pool"]
    ps, ns, pay = p["poolStats"], p["networkStats"], p.get("paymentProcessing", {})

    # Blocks the pool found in the last 24 hours (orphans excluded).
    since = datetime.now(timezone.utc) - timedelta(hours=24)
    blocks = get(API + "/blocks?page=0&pageSize=2000")
    blocks_24h = sum(
        1 for b in blocks
        if b.get("status") != "orphaned"
        and datetime.fromisoformat(b["created"].replace("Z", "+00:00")) >= since
    )

    stats = {
        "spec": "miningboard-pool-v1",
        "coin": "XCL",
        "algorithm": "Scrypt",
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "pool": {
            "hashrate": float(ps.get("poolHashrate") or 0),
            "miners": int(ps.get("connectedMiners") or 0),
            "blocks_24h": blocks_24h,
            "fee_percent": float(p.get("poolFeePercent") or 0),
            "payout_scheme": pay.get("payoutScheme", "PPLNS"),
            "min_payout": float(pay.get("minimumPayment") or 1),
        },
        "network": {
            "hashrate": float(ns.get("networkHashrate") or 0),
            "height": int(ns["blockHeight"]),
            "difficulty": float(ns.get("networkDifficulty") or 0),
            "block_reward": BLOCK_REWARD,
            "block_time": BLOCK_TIME,
        },
        "stratum": [
            {"url": "stratum+tcp://pool.projectxcl.com:3333", "region": "US", "tls": False},
            {"url": "stratum+tcp://pool.projectxcl.com:3334", "region": "US", "tls": False},
        ],
    }
    last = iso(p.get("lastPoolBlockTime"))
    if last:
        stats["pool"]["last_block_at"] = last

    index = {
        "spec": "miningboard-pool-index-v1",
        "pool": {
            "name": "Project XCL Pool",
            "homepage": "https://pool.projectxcl.com",
            "fee_percent": stats["pool"]["fee_percent"],
        },
        "coins": [{"coin": "XCL", "stats_url": BASE_URL + "/xcl.json"}],
    }

    write_json(os.path.join(OUT_DIR, "xcl.json"), stats)
    write_json(os.path.join(OUT_DIR, "index.json"), index)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # keep the last good files; just log the failure
        print(datetime.now(timezone.utc).isoformat(), "miningboard.py failed:", e, file=sys.stderr)
        sys.exit(1)
