#!/usr/bin/env python3
"""Check XCL Core against BasicSwap's four coin requirements on a private regtest chain.

1. UTXO scripts (custom P2WSH scripts can be funded and spent)
2. CLTV and CSV (time locks are enforced: early spends rejected, later spends accepted)
3. SegWit enabled
4. Watch-only addresses (a wallet without keys sees funds sent to an imported address)
"""
import json, os, shutil, subprocess, sys, time

from embit import ec, script as escript
from embit.transaction import Transaction, TransactionInput, TransactionOutput, SIGHASH
from embit.script import Witness

BIN = sys.argv[1]
# --legacy-regtest: for XCL Core <= 0.21.7.2, whose regtest shared mainnet's genesis (2-minute
# min-difficulty blocks) and auto-activated MWEB. Steps the clock and keeps MWEB off.
LEGACY = "--legacy-regtest" in sys.argv
DATADIR = "/tmp/xcl-regtest"
CLI = [f"{BIN}/projectxcl-cli", f"-datadir={DATADIR}", "-regtest", "-rpcuser=t", "-rpcpassword=t"]
results = []


def cli(*args, wallet=None):
    cmd = CLI + ([f"-rpcwallet={wallet}"] if wallet else []) + [str(a) for a in args]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip())
    out = r.stdout.strip()
    try:
        return json.loads(out)
    except json.JSONDecodeError:
        return out


MOCK = [int(time.time())]


def mine(n, addr):
    # XCL regtest only allows min-difficulty blocks 2+ minutes apart, so step the clock.
    if not LEGACY:
        cli("generatetoaddress", n, addr)
        return
    for _ in range(n):
        MOCK[0] += 121
        cli("setmocktime", MOCK[0])
        cli("generatetoaddress", 1, addr)


def push_num(n):
    # Minimal CScriptNum push
    if n == 0:
        return bytes([0x00])
    if 1 <= n <= 16:
        return bytes([0x50 + n])
    b = bytearray()
    while n:
        b.append(n & 0xFF); n >>= 8
    if b[-1] & 0x80:
        b.append(0)
    return bytes([len(b)]) + bytes(b)


def check(name, ok, detail=""):
    results.append((name, ok, detail))
    print(("PASS " if ok else "FAIL ") + name + (f"  ({detail})" if detail else ""))


shutil.rmtree(DATADIR, ignore_errors=True)
os.makedirs(DATADIR)
subprocess.run([f"{BIN}/projectxcld", f"-datadir={DATADIR}", "-regtest", "-daemon", "-rpcuser=t",
                "-rpcpassword=t", "-fallbackfee=0.0002", "-txindex=1"] + (["-vbparams=mweb:4000000000:4000000001"] if LEGACY else []), check=True)
for _ in range(60):
    try:
        cli("getblockcount"); break
    except RuntimeError:
        time.sleep(1)

try:
    cli("createwallet", "w")
    miner = cli("getnewaddress", wallet="w")
    mine(1400, miner)
    info = cli("getblockchaininfo")
    sf = info.get("softforks", {})
    for fork in ("csv", "segwit"):
        check(f"{fork} active", sf.get(fork, {}).get("active") is True)
    check("bip65 (CLTV) active", sf.get("bip65", {}).get("active") is True)

    # Bech32 segwit address with the xcl hrp
    a = cli("getnewaddress", "", "bech32", wallet="w")
    check("SegWit bech32 addresses", a.startswith("rxcl1"), a[:8] + "...")

    # Key we control for the custom scripts
    key = ec.PrivateKey(os.urandom(32))
    pub = key.get_public_key()

    def fund_p2wsh(ws):
        spk = escript.p2wsh(ws)
        seg = cli("decodescript", ws.data.hex())["segwit"]
        addr = seg.get("address") or seg["addresses"][0]
        txid = cli("sendtoaddress", addr, 1.0, wallet="w")
        mine(1, miner)
        tx = cli("getrawtransaction", txid, "true")
        vout = next(o["n"] for o in tx["vout"] if o["scriptPubKey"]["hex"] == spk.data.hex())
        return txid, vout

    def spend(ws, txid, vout, sequence=0xFFFFFFFE, locktime=0):
        dest = escript.Script(bytes.fromhex(cli("getaddressinfo", cli("getnewaddress", wallet="w"), wallet="w")["scriptPubKey"]))
        tx = Transaction(vin=[TransactionInput(bytes.fromhex(txid), vout, sequence=sequence)],
                         vout=[TransactionOutput(int(0.999 * 1e8), dest)], locktime=locktime)
        h = tx.sighash_segwit(0, ws, int(1e8), SIGHASH.ALL)
        sig = key.sign(h).serialize() + bytes([SIGHASH.ALL])
        tx.vin[0].witness = Witness([sig, ws.data])
        return tx.serialize().hex()

    def accepted(rawhex):
        r = cli("testmempoolaccept", json.dumps([rawhex]))[0]
        return r["allowed"], r.get("reject-reason", "")

    # CSV: <10> OP_CSV OP_DROP <pub> OP_CHECKSIG
    ws_csv = escript.Script(push_num(10) + bytes([0xB2, 0x75, 33]) + pub.sec() + bytes([0xAC]))
    txid, vout = fund_p2wsh(ws_csv)
    ok_early, why = accepted(spend(ws_csv, txid, vout, sequence=10))
    check("CSV: early spend rejected", not ok_early, why)
    mine(10, miner)
    ok_late, why = accepted(spend(ws_csv, txid, vout, sequence=10))
    check("CSV: spend after 10 blocks accepted", ok_late, why)

    # CLTV: <height> OP_CLTV OP_DROP <pub> OP_CHECKSIG
    lock_h = cli("getblockcount") + 20
    ws_cltv = escript.Script(push_num(lock_h) + bytes([0xB1, 0x75, 33]) + pub.sec() + bytes([0xAC]))
    txid, vout = fund_p2wsh(ws_cltv)
    ok_early, why = accepted(spend(ws_cltv, txid, vout, locktime=lock_h))
    check("CLTV: spend before lock height rejected", not ok_early, why)
    mine(25, miner)
    raw = spend(ws_cltv, txid, vout, locktime=lock_h)
    ok_late, why = accepted(raw)
    check("CLTV: spend after lock height accepted", ok_late, why)
    if ok_late:
        cli("sendrawtransaction", raw); mine(1, miner)
        check("Custom P2WSH script spend mined", True)

    # Hash-locked script like BasicSwap's secret-hash swaps: OP_SHA256 <h> OP_EQUALVERIFY <pub> OP_CHECKSIG
    import hashlib
    secret = os.urandom(32)
    ws_h = escript.Script(bytes([0xA8, 32]) + hashlib.sha256(secret).digest() + bytes([0x88, 33]) + pub.sec() + bytes([0xAC]))
    txid, vout = fund_p2wsh(ws_h)
    dest = escript.Script(bytes.fromhex(cli("getaddressinfo", cli("getnewaddress", wallet="w"), wallet="w")["scriptPubKey"]))
    tx = Transaction(vin=[TransactionInput(bytes.fromhex(txid), vout)], vout=[TransactionOutput(int(0.999e8), dest)])
    sig = key.sign(tx.sighash_segwit(0, ws_h, int(1e8), SIGHASH.ALL)).serialize() + bytes([SIGHASH.ALL])
    tx.vin[0].witness = Witness([sig, secret, ws_h.data])
    ok, why = accepted(tx.serialize().hex())
    check("Hash-lock (secret reveal) spend accepted", ok, why)

    # Watch-only: wallet without private keys imports an address and sees incoming funds
    cli("createwallet", "watch", "true", "true")  # disable_private_keys, blank
    target = cli("getnewaddress", "", "bech32", wallet="w")
    cli("importaddress", target, "", "false", wallet="watch")
    cli("sendtoaddress", target, 2.5, wallet="w")
    mine(1, miner)
    unspent = cli("listunspent", 1, 9999999, json.dumps([target]), wallet="watch")
    check("Watch-only: imported address sees funds", len(unspent) == 1 and abs(unspent[0]["amount"] - 2.5) < 1e-8,
          f"{len(unspent)} utxo(s)")
    check("Watch-only: wallet holds no keys", cli("getwalletinfo", wallet="watch")["private_keys_enabled"] is False)
finally:
    try:
        cli("stop")
    except Exception:
        pass

print()
failed = [r for r in results if not r[1]]
print(f"{len(results) - len(failed)}/{len(results)} checks passed")
sys.exit(1 if failed else 0)
