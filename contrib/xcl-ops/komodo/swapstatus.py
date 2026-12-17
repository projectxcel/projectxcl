#!/usr/bin/env python3
"""Show the latest KDF swap on each test node: events so far and transaction ids.
Usage: python3 swapstatus.py"""
import json, subprocess

EXPLORER = {"XCL": "https://explorer.projectxcl.com/tx/", "LTC": "https://blockchair.com/litecoin/transaction/"}

def rpc(role, method, params):
    pw = json.load(open(f"/opt/kdf/{role}/MM2.json"))["rpc_password"]
    body = json.dumps({"userpass": pw, "method": method, **params})
    out = subprocess.run(["docker", "exec", "-i", f"kdf-{role}", "curl", "-s", "--max-time", "60",
                          "-H", "Content-Type: application/json", "--data-binary", "@-", "http://127.0.0.1:7783"],
                         input=body.encode(), capture_output=True).stdout
    return json.loads(out)

for role in ("maker", "taker"):
    swaps = rpc(role, "my_recent_swaps", {"limit": 1})["result"]["swaps"]
    if not swaps:
        print(f"{role}: no swaps yet"); continue
    s = swaps[0]
    print(f"{role}: swap {s['uuid']}  type={s.get('type')}")
    for e in s["events"]:
        ev = e["event"]; data = ev.get("data") or {}
        txid = data.get("tx_hash") if isinstance(data, dict) else None
        print(f"   {ev['type']}" + (f"  tx={txid}" if txid else ""))
    print("   finished:", s.get("is_finished", "?"), " success_events:", len(s.get("success_events", [])))
