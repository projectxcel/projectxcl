"""Shared engine for the XCL tip bots (Discord and Telegram).

Balances are kept in a local SQLite ledger in satoshis (1 XCL = 100,000,000).
Coins live in the `tipbot` wallet of the pool server's XCL node: deposits arrive at
a per-user address, tips only move ledger balances, withdrawals send on-chain.
"""
import functools, os, re, sqlite3, sys, threading, time
from decimal import Decimal, InvalidOperation

sys.path.insert(0, '/root/community')
from common import rpc  # noqa: E402

DB = '/root/tipbot/data/tipbot.db'
WALLET = 'tipbot'
COIN = 100_000_000
MIN_TIP = Decimal('0.01')
MAX_TIP = Decimal('10000')
# Sunset (Dec 21 2026): the bot is withdraw-only until SUNSET_DATE, then shuts down for good.
# No tips, no new deposit addresses; withdrawals of any size (down to the fee) and "all" are allowed.
# Stray deposits to old addresses are still credited so they can be withdrawn.
WITHDRAW_ONLY = True
SUNSET_DATE = 'March 5, 2027'
SUNSET_NOTICE = ('XCL itself is not shutting down, and your coins are safe. This tip bot is now withdraw-only '
                 'and closes on %s. Use /withdraw YOURADDRESS all to move your balance to your own wallet '
                 '(XCL Core or XCL Wallet for Android). Only the 0.01 XCL network fee is taken. Missed the date? '
                 'Email dev@projectxcl.com and we will still send it.' % SUNSET_DATE)
# One-time direct message to each user with a balance (sent by sunset_dm.py). No links, no request to send XCL.
SUNSET_DM = ('Hi, this is the official XCL tip bot. XCL itself is not shutting down, but this bot is being '
             'retired. You have %s here. Please move it to your own wallet before ' + SUNSET_DATE + ' with '
             '/withdraw YOURADDRESS all (only the 0.01 XCL network fee is taken). Missed the date? Email '
             'dev@projectxcl.com and we will still send it. We will never ask for your keys or seed words.')
MIN_WITHDRAW = Decimal('1')
SUNSET_MIN_WITHDRAW = Decimal('0.01')  # during the sunset any balance above the fee can leave
WITHDRAW_FEE = Decimal('0.01')         # covers the network fee
DAILY_WITHDRAW_LIMIT = Decimal('5000')  # per account
DEPOSIT_CONFS = 3
PAUSE_FILE = '/root/tipbot/data/PAUSE'  # create this file to pause tips and withdrawals
OFFICIAL = {'telegram': '@XCLTIPBOT', 'site': 'community.projectxcl.com/#official'}


# One connection is shared by the bot's threads; this lock keeps their database work apart.
LOCK = threading.RLock()


def locked(fn):
    @functools.wraps(fn)
    def wrapper(*a, **k):
        with LOCK:
            return fn(*a, **k)
    return wrapper


class TipError(Exception):
    """A user-facing error; the message is shown as-is."""


def db():
    os.makedirs(os.path.dirname(DB), exist_ok=True)
    c = sqlite3.connect(DB, timeout=30, isolation_level=None, check_same_thread=False)
    c.execute('PRAGMA journal_mode=WAL')
    c.executescript('''
      CREATE TABLE IF NOT EXISTS accounts(id INTEGER PRIMARY KEY, platform TEXT, uid TEXT, name TEXT,
        address TEXT, balance INTEGER NOT NULL DEFAULT 0 CHECK(balance >= 0), created INTEGER, UNIQUE(platform, uid));
      CREATE INDEX IF NOT EXISTS acc_name ON accounts(platform, name);
      CREATE INDEX IF NOT EXISTS acc_addr ON accounts(address);
      CREATE TABLE IF NOT EXISTS credits(outpoint TEXT PRIMARY KEY, account INTEGER, sats INTEGER, at INTEGER);
      CREATE TABLE IF NOT EXISTS ledger(id INTEGER PRIMARY KEY, kind TEXT, src INTEGER, dst INTEGER, sats INTEGER,
        ref TEXT, at INTEGER);
    ''')
    return c


def to_sats(text):
    try:
        d = Decimal(str(text).strip().replace(',', ''))
    except (InvalidOperation, ValueError):
        raise TipError('That amount is not a number.')
    if d != d.quantize(Decimal('0.00000001')):
        raise TipError('Use at most 8 decimal places.')
    return d, int(d * COIN)


def fmt(sats):
    s = f'{Decimal(sats) / COIN:.8f}'.rstrip('0').rstrip('.')
    return s + ' XCL'


@locked
def account(c, platform, uid, name=None):
    """The account for a platform user, keeping their current username.

    A username belongs to one account only: when someone takes a name, any other account still
    holding it loses it, and an account whose user has no username any more loses its old one,
    so /tip @name never reaches a former owner of the name (GHSA-2hqf-6rr5-2923).
    """
    uid = str(uid)
    name = (name or '').lstrip('@').lower() or None
    row = c.execute('SELECT id, name FROM accounts WHERE platform=? AND uid=?', (platform, uid)).fetchone()
    if row:
        acct = row[0]
        if name != row[1]:
            c.execute('UPDATE accounts SET name=? WHERE id=?', (name, acct))
    else:
        c.execute('INSERT INTO accounts(platform, uid, name, created) VALUES(?,?,?,?)',
                  (platform, uid, name, int(time.time())))
        acct = c.execute('SELECT last_insert_rowid()').fetchone()[0]
    if name:
        c.execute('UPDATE accounts SET name=NULL WHERE platform=? AND name=? AND id!=?', (platform, name, acct))
    return acct


@locked
def find_by_name(c, platform, name):
    row = c.execute('SELECT id FROM accounts WHERE platform=? AND name=?', (platform, name.lstrip('@').lower())).fetchone()
    return row[0] if row else None


@locked
def uid_of(c, acct):
    row = c.execute('SELECT uid FROM accounts WHERE id=?', (acct,)).fetchone()
    return row[0] if row else None


def tip_notice(sender, sats, where=None, new_balance=None):
    """The direct message a tipped user receives. Plain text only: no links, no requests."""
    text = f'{sender} tipped you {fmt(sats)}'
    if where:
        text += f' in {where}'
    text += '.'
    if new_balance is not None:
        text += f' Your tip balance is now {fmt(new_balance)}.'
    return text + ' Use /balance to check it or /withdraw to move it to your wallet.'


@locked
def balance(c, acct):
    return c.execute('SELECT balance FROM accounts WHERE id=?', (acct,)).fetchone()[0]


@locked
def deposit_address(c, acct):
    if WITHDRAW_ONLY:
        raise TipError(SUNSET_NOTICE)
    row = c.execute('SELECT address FROM accounts WHERE id=?', (acct,)).fetchone()
    if row and row[0]:
        return row[0]
    addr = rpc('getnewaddress', ['acct:%d' % acct, 'bech32'], wallet=WALLET)
    c.execute('UPDATE accounts SET address=? WHERE id=?', (addr, acct))
    return addr


@locked
def paused():
    return os.path.exists(PAUSE_FILE)


def tip(c, src, dst, amount_text):
    if WITHDRAW_ONLY:
        raise TipError(SUNSET_NOTICE)
    if paused():
        raise TipError('The tip bot is paused for maintenance. Balances are safe.')
    if src == dst:
        raise TipError("You can't tip yourself.")
    d, sats = to_sats(amount_text)
    if d < MIN_TIP or d > MAX_TIP:
        raise TipError(f'Tips must be between {MIN_TIP} and {MAX_TIP} XCL.')
    c.execute('BEGIN IMMEDIATE')
    try:
        if balance(c, src) < sats:
            raise TipError(f'Not enough balance. You have {fmt(balance(c, src))}.')
        c.execute('UPDATE accounts SET balance=balance-? WHERE id=?', (sats, src))
        c.execute('UPDATE accounts SET balance=balance+? WHERE id=?', (sats, dst))
        c.execute('INSERT INTO ledger(kind, src, dst, sats, at) VALUES("tip",?,?,?,?)', (src, dst, sats, int(time.time())))
        c.execute('COMMIT')
    except Exception:
        c.execute('ROLLBACK')
        raise
    return sats


@locked
def withdraw(c, acct, address, amount_text):
    if paused():
        raise TipError('Withdrawals are paused for maintenance. Balances are safe.')
    owed, held = solvency(c)
    if held < owed:
        raise TipError('Withdrawals are paused while the bot wallet is checked. Balances are safe.')
    address = address.strip()
    fee = int(WITHDRAW_FEE * COIN)
    if str(amount_text).strip().lower() in ('all', 'max'):
        # Whole balance minus the fee, capped at what is left of today's limit.
        day_ago = int(time.time()) - 86400
        used = c.execute('SELECT COALESCE(SUM(sats),0) FROM ledger WHERE kind="withdraw" AND src=? AND at>? AND ref!="failed-refunded"', (acct, day_ago)).fetchone()[0]
        sats = min(balance(c, acct) - fee, int(DAILY_WITHDRAW_LIMIT * COIN) - used)
        if sats <= 0:
            raise TipError('Nothing to withdraw: your balance is %s and the fee is %s.' % (fmt(balance(c, acct)), fmt(fee)))
        amount_text = str(Decimal(sats) / COIN)
    d, sats = to_sats(amount_text)
    min_w = SUNSET_MIN_WITHDRAW if WITHDRAW_ONLY else MIN_WITHDRAW
    if d < min_w:
        raise TipError(f'The minimum withdrawal is {min_w} XCL.')
    if not re.fullmatch(r'[A-Za-z0-9]{26,90}', address) or not rpc('validateaddress', [address]).get('isvalid'):
        raise TipError('That is not a valid XCL address.')
    fee = int(WITHDRAW_FEE * COIN)
    day_ago = int(time.time()) - 86400
    c.execute('BEGIN IMMEDIATE')
    try:
        used = c.execute('SELECT COALESCE(SUM(sats),0) FROM ledger WHERE kind="withdraw" AND src=? AND at>? AND ref!="failed-refunded"', (acct, day_ago)).fetchone()[0]
        if used + sats > int(DAILY_WITHDRAW_LIMIT * COIN):
            raise TipError(f'Daily withdrawal limit is {DAILY_WITHDRAW_LIMIT} XCL. Try again later.')
        if balance(c, acct) < sats + fee:
            raise TipError(f'Not enough balance for {fmt(sats)} plus the {fmt(fee)} fee. You have {fmt(balance(c, acct))}.')
        c.execute('UPDATE accounts SET balance=balance-? WHERE id=?', (sats + fee, acct))
        c.execute('INSERT INTO ledger(kind, src, sats, ref, at) VALUES("withdraw",?,?,?,?)', (acct, sats, 'pending', int(time.time())))
        row_id = c.execute('SELECT last_insert_rowid()').fetchone()[0]
        c.execute('COMMIT')
    except Exception:
        c.execute('ROLLBACK')
        raise
    c.execute('UPDATE ledger SET ref=? WHERE id=?', ('sending', row_id))
    try:
        txid = rpc('sendtoaddress', [address, float(d), withdraw_comment(row_id)], wallet=WALLET)
    except RuntimeError:
        # The node answered with an error, so it sent nothing: refund now.
        refund_withdrawal(c, row_id, acct, sats + fee)
        raise TipError('The withdrawal could not be sent right now. Your balance was not charged.')
    except Exception:
        # No answer (timeout, lost connection): the node may have sent it. Never refund blindly;
        # resolve_withdrawals() settles it from the wallet's own history (GHSA-2hqf-6rr5-2923).
        c.execute('UPDATE ledger SET ref=? WHERE id=?', ('uncertain:%d' % int(time.time()), row_id))
        raise TipError('Your withdrawal is being confirmed. If it was not sent, your balance is '
                       'returned automatically within %d minutes.' % UNCERTAIN_MINUTES)
    c.execute('UPDATE ledger SET ref=? WHERE id=?', (txid, row_id))
    return sats, fee, txid


UNCERTAIN_MINUTES = 30


def withdraw_comment(row_id):
    return 'tipbot withdrawal #%d' % row_id


def refund_withdrawal(c, row_id, acct, total):
    c.execute('BEGIN IMMEDIATE')
    c.execute('UPDATE accounts SET balance=balance+? WHERE id=?', (total, acct))
    c.execute('UPDATE ledger SET ref="failed-refunded" WHERE id=?', (row_id,))
    c.execute('COMMIT')


def _wallet_sends(wanted):
    """txid of each wanted wallet comment, searching the whole tipbot wallet history."""
    found, skip = {}, 0
    while True:
        page = rpc('listtransactions', ['*', 500, skip, False], wallet=WALLET)
        for t in page:
            if t.get('category') == 'send' and t.get('comment') in wanted and t['comment'] not in found:
                found[t['comment']] = t['txid']
        if len(page) < 500 or len(found) == len(wanted):
            return found
        skip += 500


@locked
def resolve_withdrawals(c, now=None):
    """Settle withdrawals whose send had an unknown outcome. Paid if the wallet has the tagged send;
    refunded only if it still has none UNCERTAIN_MINUTES later. Returns (paid, refunded)."""
    now = int(now or time.time())
    fee = int(WITHDRAW_FEE * COIN)
    rows = c.execute('SELECT id, src, sats, ref, at FROM ledger WHERE kind="withdraw" '
                     'AND (ref LIKE "uncertain:%" OR (ref="sending" AND at<?))', (now - 600,)).fetchall()
    if not rows:
        return 0, 0
    found = _wallet_sends({withdraw_comment(r[0]) for r in rows})
    paid = refunded = 0
    for row_id, acct, sats, ref, at in rows:
        txid = found.get(withdraw_comment(row_id))
        if txid:
            c.execute('UPDATE ledger SET ref=? WHERE id=?', (txid, row_id))
            paid += 1
            continue
        since = int(ref.split(':', 1)[1]) if ref.startswith('uncertain:') else at
        if now - since > UNCERTAIN_MINUTES * 60:
            refund_withdrawal(c, row_id, acct, sats + fee)
            refunded += 1
    return paid, refunded


@locked
def scan_deposits(c):
    """Credit confirmed deposits once per output. Returns a list of (account, sats, txid)."""
    addr_map = dict(c.execute('SELECT address, id FROM accounts WHERE address IS NOT NULL').fetchall())
    if not addr_map:
        return []
    credited = []
    for t in rpc('listsinceblock', ['', DEPOSIT_CONFS], wallet=WALLET)['transactions']:
        if t.get('category') != 'receive' or t.get('confirmations', 0) < DEPOSIT_CONFS:
            continue
        acct = addr_map.get(t.get('address'))
        if not acct:
            continue
        op = '%s:%d' % (t['txid'], t['vout'])
        sats = int(round(Decimal(str(t['amount'])) * COIN))
        c.execute('BEGIN IMMEDIATE')
        try:
            if c.execute('SELECT 1 FROM credits WHERE outpoint=?', (op,)).fetchone():
                c.execute('ROLLBACK')
                continue
            c.execute('INSERT INTO credits VALUES(?,?,?,?)', (op, acct, sats, int(time.time())))
            c.execute('UPDATE accounts SET balance=balance+? WHERE id=?', (sats, acct))
            c.execute('INSERT INTO ledger(kind, dst, sats, ref, at) VALUES("deposit",?,?,?,?)', (acct, sats, t['txid'], int(time.time())))
            c.execute('COMMIT')
            credited.append((acct, sats, t['txid']))
        except Exception:
            c.execute('ROLLBACK')
            raise
    return credited


@locked
def solvency(c):
    owed = c.execute('SELECT COALESCE(SUM(balance),0) FROM accounts').fetchone()[0]
    held = int(Decimal(str(rpc('getbalances', wallet=WALLET)['mine']['trusted'])) * COIN)
    return owed, held


HELP_ACTIVE = (
    'XCL tip bot\n'
    '/balance: your balance\n'
    '/deposit: your deposit address (credited after %d confirmations)\n'
    '/tip: send XCL to someone (min %s)\n'
    '/withdraw ADDRESS AMOUNT: send XCL to any address (min %s, fee %s)\n'
    'Balances are held by the bot. Keep only small amounts here.\n\n'
    'Tip privately: on Discord, set private to True on /tip. On Telegram, send /tip @username AMOUNT '
    'in a direct message with me. Either way, the person you tip gets a direct message saying who tipped them '
    'and how much.\n\n'
    'Stay safe: the only official tip bot is %s on Telegram and XCL Tip Bot on Discord. The only message it ever '
    'sends you on its own is a notice that someone tipped you, and that notice never has links or asks you to do '
    'anything. It never asks for private keys, seed words or passwords, and never asks you to send XCL to anyone. '
    'Check any address at %s before sending.' % (DEPOSIT_CONFS, MIN_TIP, MIN_WITHDRAW, WITHDRAW_FEE, OFFICIAL['telegram'], OFFICIAL['site'])
)
DEPOSIT_NOTE = ('Only send to an address the bot gives you in a private chat. You can confirm it belongs to '
                'the official bot at %s.' % OFFICIAL['site'])


HELP = ('XCL tip bot (withdraw-only until %s)\n'
        '/balance: your balance\n'
        '/withdraw ADDRESS all: send your whole balance to your own XCL address (fee %s)\n'
        '/withdraw ADDRESS AMOUNT: send part of it\n\n' % (SUNSET_DATE, WITHDRAW_FEE)
        + SUNSET_NOTICE + '\n\n'
        'Stay safe: the bot never asks for private keys, seed words or passwords, and never asks you to send XCL to anyone.'
        ) if WITHDRAW_ONLY else HELP_ACTIVE
