#!/usr/bin/env python3
"""Seal the XCL 2027 Time Capsule.

After 2027-01-01 00:00 UTC: build a Merkle tree over every message's leaf (in message order),
record the root on the XCL chain in one OP_RETURN transaction from the 'capsule' wallet,
wait for it to confirm, and write sealed.json with the txid, block and a proof for every message.

  seal.py --dry-run     build the tree and show what would be sent (no transaction)
  seal.py               seal for real (refuses before the close time or if already sealed)
  seal.py --resume      finish a seal whose transaction was already sent (waits for the block)

Only the 32-byte root goes on chain, prefixed with the ASCII tag XCLCAP27.
"""
import hashlib, json, os, sqlite3, sys, time
from datetime import datetime, timezone

sys.path.insert(0, '/root/community')
HOME = os.environ.get('CAPSULE_HOME', '/root/capsule')
DB = os.path.join(HOME, 'capsule.db')
SEALED = os.path.join(HOME, 'sealed.json')
PENDING = os.path.join(HOME, 'seal-pending.json')
CLOSES = datetime(2027, 1, 1, tzinfo=timezone.utc)
WALLET = 'capsule'
PREFIX = b'XCLCAP27'


def h2(a, b):
    return hashlib.sha256(bytes.fromhex(a) + bytes.fromhex(b)).hexdigest()


def merkle(leaves):
    """Return (root, proofs) where proofs[i] is a list of [side, hash] pairs, side 'L' or 'R'
    meaning the sibling sits on that side. Odd levels duplicate the last node."""
    if not leaves:
        raise SystemExit('no messages to seal')
    level = list(leaves)
    idx = list(range(len(leaves)))
    proofs = [[] for _ in leaves]
    pos = list(range(len(leaves)))          # position of each original leaf in the current level
    while len(level) > 1:
        if len(level) % 2:
            level.append(level[-1])
        nxt = [h2(level[i], level[i + 1]) for i in range(0, len(level), 2)]
        for k in idx:
            p = pos[k]
            if p % 2 == 0:
                proofs[k].append(['R', level[p + 1]])
            else:
                proofs[k].append(['L', level[p - 1]])
            pos[k] = p // 2
        level = nxt
    return level[0], proofs


def verify(leaf, proof, root):
    x = leaf
    for side, sib in proof:
        x = h2(sib, x) if side == 'L' else h2(x, sib)
    return x == root


def save(path, obj):
    tmp = path + '.tmp'
    with open(tmp, 'w') as f:
        json.dump(obj, f, indent=1)
    os.replace(tmp, path)


def main():
    dry = '--dry-run' in sys.argv
    resume = '--resume' in sys.argv
    if os.path.exists(SEALED):
        raise SystemExit('already sealed: %s' % SEALED)
    if not dry and datetime.now(timezone.utc) < CLOSES:
        raise SystemExit('the capsule closes at %s; not sealing yet' % CLOSES.isoformat())

    c = sqlite3.connect(DB)
    rows = c.execute('SELECT n, id, leaf FROM messages ORDER BY n').fetchall()
    ids = [r[1] for r in rows]
    leaves = [r[2] for r in rows]
    root, proofs = merkle(leaves)
    assert all(verify(l, p, root) for l, p in zip(leaves, proofs))
    data = (PREFIX + bytes.fromhex(root)).hex()
    print('messages: %d  root: %s' % (len(leaves), root))
    print('OP_RETURN data: %s (%d bytes)' % (data, len(data) // 2))
    if dry:
        print('dry run: nothing sent')
        return

    from common import rpc
    if resume and os.path.exists(PENDING):
        pend = json.load(open(PENDING))
        if pend['root'] != root:
            raise SystemExit('pending root %s does not match the current tree %s' % (pend['root'], root))
        txid = pend['txid']
    else:
        if os.path.exists(PENDING):
            raise SystemExit('a seal was already sent (%s); run with --resume' % PENDING)
        raw = rpc('createrawtransaction', [[], [{'data': data}]])
        funded = rpc('fundrawtransaction', [raw, {'changePosition': 1}], wallet=WALLET)
        signed = rpc('signrawtransactionwithwallet', [funded['hex']], wallet=WALLET)
        if not signed.get('complete'):
            raise SystemExit('signing failed')
        txid = rpc('sendrawtransaction', [signed['hex']])
        save(PENDING, {'root': root, 'txid': txid, 'count': len(leaves), 'sentAt': int(time.time())})
        print('sent', txid)

    # wait for the first confirmation (blocks are ~1 minute; allow a long stall)
    for _ in range(720):
        tx = rpc('getrawtransaction', [txid, True])
        if tx.get('blockhash'):
            blk = rpc('getblockheader', [tx['blockhash']])
            break
        time.sleep(30)
    else:
        raise SystemExit('not confirmed yet; run seal.py --resume later')

    save(SEALED, {
        'root': root, 'txid': txid, 'block': blk['height'], 'blockHash': tx['blockhash'],
        'blockTime': blk['time'], 'count': len(leaves), 'prefix': PREFIX.decode(),
        'leafFormat': 'sha256("xcl-capsule-2027|" + id + "|" + salt + "|" + name + "|" + message)',
        'tree': 'sha256(left || right) over the leaves in message order; an odd level repeats its last node',
        'proofs': dict(zip(ids, proofs)),
    })
    c.execute('UPDATE messages SET iph=NULL')   # spam-limit data is no longer needed
    c.commit()
    print('sealed in block', blk['height'])


if __name__ == '__main__':
    main()
