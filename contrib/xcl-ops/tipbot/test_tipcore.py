#!/usr/bin/env python3
"""Run: python3 test_tipcore.py   (temporary database, simulated node; touches nothing real)

GHSA-2hqf-6rr5-2923: a withdrawal whose send had no reply must not be refunded while the coins
may have left, and /tip @name must never reach a former owner of the name.
"""
import os, sys, tempfile, types, socket

node = {'mode': 'ok', 'sends': [], 'wallet': []}


def fake_rpc(method, params=None, wallet=None, timeout=120):
    params = params or []
    if method == 'validateaddress':
        return {'isvalid': True}
    if method == 'getbalances':
        return {'mine': {'trusted': 1_000_000}}
    if method == 'listtransactions':
        _, count, skip, _ = params
        return node['wallet'][skip:skip + count]
    if method == 'sendtoaddress':
        if node['mode'] == 'refuse':
            raise RuntimeError('sendtoaddress: Insufficient funds')
        if node['mode'] == 'timeout_no_send':
            raise socket.timeout('timed out')
        txid = 'tx%d' % (len(node['sends']) + 1)
        node['sends'].append((params[0], params[1], params[2]))
        node['wallet'].insert(0, {'category': 'send', 'comment': params[2], 'txid': txid})
        if node['mode'] == 'timeout_after_send':
            raise socket.timeout('timed out')
        return txid
    raise AssertionError(method)


sys.modules['common'] = types.SimpleNamespace(rpc=fake_rpc)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tipcore  # noqa: E402

tipcore.DB = os.path.join(tempfile.mkdtemp(), 'tipbot.db')
tipcore.PAUSE_FILE = os.path.join(tempfile.mkdtemp(), 'PAUSE')
c = tipcore.db()
fails = 0


def ok(cond, msg):
    global fails
    print(('PASS ' if cond else 'FAIL ') + msg)
    fails += 0 if cond else 1


def bal(a):
    return c.execute('SELECT balance FROM accounts WHERE id=?', (a,)).fetchone()[0]


def ref(row):
    return c.execute('SELECT ref FROM ledger WHERE id=?', (row,)).fetchone()[0]


def last_row():
    return c.execute('SELECT MAX(id) FROM ledger').fetchone()[0]


COIN, FEE = tipcore.COIN, int(tipcore.WITHDRAW_FEE * tipcore.COIN)
ADDR = 'xcl1qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq'

# ---------- usernames (issue 5) ----------
alice = tipcore.account(c, 'telegram', 1, 'Alice')
ok(tipcore.find_by_name(c, 'telegram', '@alice') == alice, 'name lookup works')
tipcore.account(c, 'telegram', 1, 'alice_new')            # Alice renames herself
mallory = tipcore.account(c, 'telegram', 2, 'alice')       # someone else takes the old name
ok(tipcore.find_by_name(c, 'telegram', 'alice') == mallory, '@alice now reaches the new owner only')
ok(tipcore.find_by_name(c, 'telegram', 'alice_new') == alice, 'Alice is found under her new name')
bob = tipcore.account(c, 'telegram', 3, 'bob')
tipcore.account(c, 'telegram', 3, None)                     # Bob removes his username
carol = tipcore.account(c, 'telegram', 4, 'bob')
ok(tipcore.find_by_name(c, 'telegram', 'bob') == carol, 'a dropped name stops pointing at its old owner')
dave_old = tipcore.account(c, 'telegram', 5, 'dave')
tipcore.account(c, 'telegram', 6, 'dave')                   # claimed while the old owner never came back
ok(c.execute('SELECT name FROM accounts WHERE id=?', (dave_old,)).fetchone()[0] is None,
   'when a name is claimed, other accounts holding it lose it')
ok(tipcore.find_by_name(c, 'discord', 'alice') is None, 'names are kept per platform')

# ---------- withdrawals (issue 2) ----------
c.execute('UPDATE accounts SET balance=? WHERE id=?', (100 * COIN, alice))

node['mode'] = 'ok'
tipcore.withdraw(c, alice, ADDR, '10')
ok(bal(alice) == 90 * COIN - FEE and ref(last_row()).startswith('tx'), 'normal withdrawal: charged once, txid recorded')
ok(node['sends'][-1][2] == 'tipbot withdrawal #%d' % last_row(), 'send is tagged with its ledger row')

node['mode'] = 'refuse'
before = bal(alice)
try:
    tipcore.withdraw(c, alice, ADDR, '5')
except tipcore.TipError:
    pass
ok(bal(alice) == before and ref(last_row()) == 'failed-refunded', 'node refused: refunded at once')

node['mode'] = 'timeout_after_send'
before = bal(alice)
try:
    tipcore.withdraw(c, alice, ADDR, '20')
except tipcore.TipError as e:
    ok('being confirmed' in str(e), 'user is told the withdrawal is being confirmed, not refunded')
row = last_row()
ok(bal(alice) == before - 20 * COIN - FEE, 'reply lost after the coins left: NOT refunded')
ok(ref(row).startswith('uncertain:'), 'marked uncertain')
p, r = tipcore.resolve_withdrawals(c)
ok(p == 1 and r == 0 and ref(row).startswith('tx'), 'resolver finds the tagged send and records it as sent')
ok(sum(1 for s in node['sends'] if s[2] == 'tipbot withdrawal #%d' % row) == 1, 'coins sent exactly once')

node['mode'] = 'timeout_no_send'
before = bal(alice)
try:
    tipcore.withdraw(c, alice, ADDR, '7')
except tipcore.TipError:
    pass
row = last_row()
ok(bal(alice) == before - 7 * COIN - FEE, 'no reply and nothing sent: still held, not refunded yet')
p, r = tipcore.resolve_withdrawals(c)
ok(p == 0 and r == 0 and ref(row).startswith('uncertain:'), 'inside 30 minutes: keeps waiting')
import time as _t
p, r = tipcore.resolve_withdrawals(c, now=_t.time() + 31 * 60)
ok(r == 1 and bal(alice) == before and ref(row) == 'failed-refunded', 'after 30 minutes with no wallet send: refunded')

# crash between "sending" and the reply (process died): settled by the resolver too
node['mode'] = 'ok'
c.execute('INSERT INTO ledger(kind, src, sats, ref, at) VALUES("withdraw",?,?,?,?)', (alice, COIN, 'sending', int(_t.time()) - 3600))
crash_row = last_row()
c.execute('UPDATE accounts SET balance=balance-? WHERE id=?', (COIN + FEE, alice))
before = bal(alice)
node['wallet'].insert(0, {'category': 'send', 'comment': 'tipbot withdrawal #%d' % crash_row, 'txid': 'txcrash'})
tipcore.resolve_withdrawals(c)
ok(ref(crash_row) == 'txcrash' and bal(alice) == before, 'a send left "sending" by a crash is matched to the wallet, not refunded')
legacy = c.execute('INSERT INTO ledger(kind, src, sats, ref, at) VALUES("withdraw",?,?,?,?)', (alice, COIN, 'pending', 1)).lastrowid
tipcore.resolve_withdrawals(c, now=_t.time() + 99999)
ok(ref(legacy) == 'pending', 'old untagged "pending" rows are left alone (no blind refunds)')


if tipcore.WITHDRAW_ONLY:
    # ---------- sunset / withdraw-only ----------
    tipcore.WITHDRAW_ONLY = True  # exercise the sunset mode
    ok(tipcore.WITHDRAW_ONLY, 'withdraw-only mode is on')
    try:
        tipcore.tip(c, alice, bob, '1'); ok(False, 'tips refused')
    except tipcore.TipError as e:
        ok('withdraw-only' in str(e), 'tips refused with the sunset notice')
    try:
        tipcore.deposit_address(c, alice); ok(False, 'deposit address refused')
    except tipcore.TipError as e:
        ok('withdraw-only' in str(e), 'no new deposit addresses')
    node['mode'] = 'ok'
    c.execute('UPDATE accounts SET balance=? WHERE id=?', (int(0.5 * COIN), carol))
    s, f, tx = tipcore.withdraw(c, carol, ADDR, 'all')
    ok(s == int(0.5 * COIN) - FEE and bal(carol) == 0, 'withdraw "all" empties a small balance (below the old 1 XCL minimum)')
    c.execute('UPDATE accounts SET balance=? WHERE id=?', (6000 * COIN, bob))
    s, f, tx = tipcore.withdraw(c, bob, ADDR, 'all')
    ok(s == 5000 * COIN, '"all" is capped at the 5,000 XCL daily limit; the rest can follow tomorrow')
    c.execute('UPDATE accounts SET balance=? WHERE id=?', (int(0.005 * COIN), carol))
    try:
        tipcore.withdraw(c, carol, ADDR, 'all'); ok(False, 'dust refused')
    except tipcore.TipError as e:
        ok('Nothing to withdraw' in str(e), 'balance below the fee gets a clear message')
    ok('withdraw-only' in tipcore.SUNSET_NOTICE, 'sunset notice text ready')
print(('%d FAILED' % fails) if fails else 'all passed')
sys.exit(1 if fails else 0)
