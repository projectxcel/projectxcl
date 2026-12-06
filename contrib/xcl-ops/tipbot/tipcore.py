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
MIN_WITHDRAW = Decimal('1')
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
    uid = str(uid)
    row = c.execute('SELECT id, name FROM accounts WHERE platform=? AND uid=?', (platform, uid)).fetchone()
    if row:
        if name and name != row[1]:
            c.execute('UPDATE accounts SET name=? WHERE id=?', (name.lower(), row[0]))
        return row[0]
    c.execute('INSERT INTO accounts(platform, uid, name, created) VALUES(?,?,?,?)',
              (platform, uid, (name or '').lower() or None, int(time.time())))
    return c.execute('SELECT last_insert_rowid()').fetchone()[0]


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
    d, sats = to_sats(amount_text)
    if d < MIN_WITHDRAW:
        raise TipError(f'The minimum withdrawal is {MIN_WITHDRAW} XCL.')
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
    try:
        txid = rpc('sendtoaddress', [address, float(d), 'tipbot withdrawal'], wallet=WALLET)
    except Exception:
        c.execute('BEGIN IMMEDIATE')
        c.execute('UPDATE accounts SET balance=balance+? WHERE id=?', (sats + fee, acct))
        c.execute('UPDATE ledger SET ref="failed-refunded" WHERE id=?', (row_id,))
        c.execute('COMMIT')
        raise TipError('The withdrawal could not be sent right now. Your balance was not charged.')
    c.execute('UPDATE ledger SET ref=? WHERE id=?', (txid, row_id))
    return sats, fee, txid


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


HELP = (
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
