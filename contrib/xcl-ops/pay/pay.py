#!/usr/bin/env python3
"""Pay with XCL: invoices for pay.projectxcl.com.

Each invoice gets its own address in the `payments` wallet. A background thread
watches pending invoices and marks them seen (in the mempool) and paid (enough
confirmations). Sites can create invoices through the API and get a signed
webhook when one is paid.

  POST /api/invoices        (Bearer key)   create an invoice
  GET  /api/invoices        (Bearer key)   list your recent invoices
  GET  /api/invoices/<id>                  public status
  GET  /api/verify/<address>               is this an official XCL wallet address?
Owner only (the key in data/apikey).

Hosted merchant accounts are discontinued (Dec 2026): pay.projectxcl.com only takes
payments for Project XCL itself, and the owner's invoices stay in the payments wallet.
Merchants run their own copy of this server (see SELF-HOSTING.md), so payments go
straight to their own wallet. POST /api/merchants answers 410 and merchant keys are
no longer accepted; the old merchant code paths stay only for self-hosters who
want them (set PAY_ALLOW_MERCHANTS=1).
Listens on 127.0.0.1:4200 behind nginx.
"""
import hashlib, hmac, json, os, re, secrets, sqlite3, sys, threading, time, urllib.request
from decimal import Decimal, InvalidOperation
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

ALLOW_MERCHANTS = os.environ.get('PAY_ALLOW_MERCHANTS') == '1'  # hosted merchants are off on pay.projectxcl.com

sys.path.insert(0, '/root/community')
from common import rpc

DATA = '/root/pay/data'
DB = DATA + '/pay.db'
WALLET = 'payments'
CONFS = int(os.environ.get('PAY_CONFIRMATIONS', '3'))
COIN = 100_000_000
os.makedirs(DATA, exist_ok=True)
KEYFILE = DATA + '/apikey'
if not os.path.exists(KEYFILE):
    with open(KEYFILE, 'w') as f:
        f.write(secrets.token_urlsafe(32))
    os.chmod(KEYFILE, 0o600)
API_KEY = open(KEYFILE).read().strip()
lock = threading.Lock()
OFFICIAL_WALLETS = [('tipbot', 'XCL tip bot (@XCLTIPBOT) deposit address'), ('community', 'Community wallet'),
                    ('pool', 'Mining pool wallet'), ('payments', 'Pay with XCL invoice address'),
                    ('capsule', 'XCL 2027 Time Capsule wallet (pays the sealing fee)')]
_bridge = {'at': 0, 'addrs': set()}


def verify(address):
    if not re.fullmatch(r'[A-Za-z0-9]{26,90}', address):
        return {'address': address, 'valid': False, 'official': False}
    if not rpc('validateaddress', [address]).get('isvalid'):
        return {'address': address, 'valid': False, 'official': False}
    for w, label in OFFICIAL_WALLETS:
        if rpc('getaddressinfo', [address], wallet=w).get('ismine'):
            return {'address': address, 'valid': True, 'official': True, 'owner': label}
    if time.time() - _bridge['at'] > 300:
        try:
            _bridge['addrs'] = set(json.load(urllib.request.urlopen('https://bridgecall.projectxcl.com/reserves.json', timeout=10)).get('addresses', []))
            _bridge['at'] = time.time()
        except Exception:
            pass
    if address in _bridge['addrs']:
        return {'address': address, 'valid': True, 'official': True, 'owner': 'XCL bridge to ChaosSnail'}
    return {'address': address, 'valid': True, 'official': False}


def db():
    c = sqlite3.connect(DB, timeout=30, isolation_level=None, check_same_thread=False)
    c.row_factory = sqlite3.Row
    c.execute('PRAGMA journal_mode=WAL')
    c.execute('''CREATE TABLE IF NOT EXISTS invoices(id TEXT PRIMARY KEY, sats INTEGER, memo TEXT, merchant TEXT,
        address TEXT, status TEXT, received INTEGER DEFAULT 0, txid TEXT, created INTEGER, expires INTEGER,
        paid_at INTEGER, webhook TEXT, redirect TEXT, hooked INTEGER DEFAULT 0)''')
    c.execute('''CREATE TABLE IF NOT EXISTS merchants(id INTEGER PRIMARY KEY, name TEXT, key_hash TEXT UNIQUE,
        hook_secret TEXT, payout TEXT, max_sats INTEGER, active INTEGER DEFAULT 1, created INTEGER)''')
    cols = {r[1] for r in c.execute('PRAGMA table_info(invoices)')}
    for col, typ in (('merchant_id', 'INTEGER'), ('forward_txid', 'TEXT'), ('forward_error', 'TEXT')):
        if col not in cols:
            c.execute('ALTER TABLE invoices ADD COLUMN %s %s' % (col, typ))
    return c


C = db()


def public(r):
    return {'id': r['id'], 'amount': r['sats'] / COIN, 'memo': r['memo'], 'merchant': r['merchant'], 'address': r['address'],
            'status': r['status'], 'received': r['received'] / COIN, 'txid': r['txid'], 'created': r['created'],
            'expires': r['expires'], 'paidAt': r['paid_at'], 'confirmationsRequired': CONFS, 'redirect': r['redirect'],
            'uri': 'projectxcl:%s?amount=%s' % (r['address'], format(Decimal(r['sats']) / COIN, 'f')),
            'forwardTxid': r['forward_txid'] if 'forward_txid' in r.keys() else None}


def clean(s, n):
    return re.sub(r'[\x00-\x1f<>]', '', str(s or ''))[:n]


def create(body, merchant=None):
    try:
        amt = Decimal(str(body['amount']))
    except (KeyError, InvalidOperation):
        raise ValueError('amount is required')
    if amt <= 0 or amt > 1_000_000 or amt != amt.quantize(Decimal('0.00000001')):
        raise ValueError('amount must be between 0.00000001 and 1,000,000 XCL')
    if merchant and amt * COIN > merchant['max_sats']:
        raise ValueError('amount is over your per-invoice limit of %s XCL' % (Decimal(merchant['max_sats']) / COIN))
    minutes = int(body.get('expiresMinutes', 60))
    if not 5 <= minutes <= 60 * 24 * 7:
        raise ValueError('expiresMinutes must be between 5 and 10080')
    for k in ('webhook', 'redirect'):
        if body.get(k) and not re.fullmatch(r'https://[^\s]{4,300}', body[k]):
            raise ValueError(k + ' must be an https URL')
    iid = secrets.token_urlsafe(9)
    addr = rpc('getnewaddress', ['inv:' + iid, 'bech32'], wallet=WALLET)
    now = int(time.time())
    shown = clean(body.get('merchant'), 80) or (merchant['name'] if merchant else '')
    C.execute('INSERT INTO invoices(id,sats,memo,merchant,address,status,created,expires,webhook,redirect,merchant_id) VALUES(?,?,?,?,?,?,?,?,?,?,?)',
              (iid, int(amt * COIN), clean(body.get('memo'), 200), shown, addr, 'pending', now,
               now + minutes * 60, body.get('webhook'), body.get('redirect'), merchant['id'] if merchant else None))
    return public(C.execute('SELECT * FROM invoices WHERE id=?', (iid,)).fetchone())


def hook(r):
    if not r['webhook'] or r['hooked']:
        return
    body = json.dumps({'event': 'invoice.' + r['status'], 'invoice': public(r)}).encode()
    secret = API_KEY
    if r['merchant_id']:
        m = C.execute('SELECT hook_secret FROM merchants WHERE id=?', (r['merchant_id'],)).fetchone()
        secret = m['hook_secret'] if m else API_KEY
    sig = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    try:
        urllib.request.urlopen(urllib.request.Request(r['webhook'], data=body, headers={
            'Content-Type': 'application/json', 'X-XCL-Signature': sig}), timeout=10)
        if r['status'] == 'paid':
            C.execute('UPDATE invoices SET hooked=1 WHERE id=?', (r['id'],))
    except Exception as e:
        print('webhook failed', r['id'], e, flush=True)


def _sent_txid(iid):
    """If a forward for this invoice already went out, return its txid (looks at the wallet's own history)."""
    for t in rpc('listtransactions', ['*', 500], wallet=WALLET):
        if t.get('category') == 'send' and t.get('comment') == 'invoice ' + iid:
            return t['txid']
    return None


def forward(r):
    """Send a paid merchant invoice's coins on to the merchant (network fee taken from the amount).
    Exactly once: the invoice is marked 'sending' first, and a lost reply is resolved from wallet history."""
    m = C.execute('SELECT * FROM merchants WHERE id=?', (r['merchant_id'],)).fetchone()
    if not m:
        return
    prior = _sent_txid(r['id'])
    if prior:
        C.execute('UPDATE invoices SET forward_txid=?, forward_error=NULL WHERE id=?', (prior, r['id']))
        return
    C.execute("UPDATE invoices SET forward_txid='sending' WHERE id=? AND forward_txid IS NULL", (r['id'],))
    amount = float(Decimal(r['received']) / COIN)
    try:
        txid = rpc('sendtoaddress', [m['payout'], amount, 'invoice ' + r['id'], '', True], wallet=WALLET)
    except Exception as e:
        txid = _sent_txid(r['id'])
        if not txid:
            C.execute('UPDATE invoices SET forward_txid=NULL, forward_error=? WHERE id=?', (str(e)[:200], r['id']))
            print('forward failed', r['id'], e, flush=True)
            return
    C.execute('UPDATE invoices SET forward_txid=?, forward_error=NULL WHERE id=?', (txid, r['id']))
    print('forwarded', r['id'], amount, 'to merchant', m['id'], txid, flush=True)


def watch():
    while True:
        try:
            now = int(time.time())
            for r in C.execute("SELECT * FROM invoices WHERE status='paid' AND merchant_id IS NOT NULL AND (forward_txid IS NULL OR forward_txid='sending')").fetchall():
                forward(r)
            for r in C.execute("SELECT * FROM invoices WHERE status IN ('pending','seen') OR (status='paid' AND hooked=0 AND webhook IS NOT NULL)").fetchall():
                if r['status'] == 'paid':
                    hook(r)
                    continue
                seen = int(Decimal(str(rpc('getreceivedbyaddress', [r['address'], 0], wallet=WALLET))) * COIN)
                conf = int(Decimal(str(rpc('getreceivedbyaddress', [r['address'], CONFS], wallet=WALLET))) * COIN)
                status = r['status']
                if conf >= r['sats']:
                    status = 'paid'
                elif seen >= r['sats']:
                    status = 'seen'
                elif now > r['expires'] and seen == 0:
                    status = 'expired'
                if status != r['status'] or seen != r['received']:
                    txid = r['txid']
                    if seen and not txid:
                        txs = [t for t in rpc('listreceivedbyaddress', [0, False, False, r['address']], wallet=WALLET) if t['address'] == r['address']]
                        txid = txs[0]['txids'][0] if txs and txs[0]['txids'] else None
                    C.execute('UPDATE invoices SET status=?, received=?, txid=?, paid_at=? WHERE id=?',
                              (status, seen, txid, now if status == 'paid' else None, r['id']))
                    if status in ('seen', 'paid'):
                        hook(C.execute('SELECT * FROM invoices WHERE id=?', (r['id'],)).fetchone())
        except Exception as e:
            print('watch error', e, flush=True)
        time.sleep(15)


class H(BaseHTTPRequestHandler):
    server_version = 'xcl-pay'

    def log_message(self, fmt, *args):
        pass

    def send(self, code, obj, cors=False):
        b = json.dumps(obj).encode()
        self.send_response(code)
        if cors:
            self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Content-Type', 'application/json')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def who(self):
        """Returns 'owner', a merchant row, or None."""
        h = self.headers.get('Authorization', '')
        if not h.startswith('Bearer '):
            return None
        key = h[7:].strip()
        if hmac.compare_digest(key, API_KEY):
            return 'owner'
        m = C.execute('SELECT * FROM merchants WHERE key_hash=?', (hashlib.sha256(key.encode()).hexdigest(),)).fetchone()
        if m and not ALLOW_MERCHANTS:
            return None
        return m if m and m['active'] else None

    def body(self):
        n = int(self.headers.get('Content-Length', '0'))
        if n > 4000:
            raise ValueError('request too large')
        return json.loads(self.rfile.read(n) or b'{}')

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET')
        self.end_headers()

    def do_GET(self):
        v = re.fullmatch(r'/api/verify/([A-Za-z0-9]{1,100})', self.path)
        if v:
            try:
                return self.send(200, verify(v.group(1)), cors=True)
            except Exception:
                return self.send(503, {'error': 'Could not check right now.'}, cors=True)
        m = re.fullmatch(r'/api/invoices/([A-Za-z0-9_-]{6,20})', self.path)
        if m:
            r = C.execute('SELECT * FROM invoices WHERE id=?', (m.group(1),)).fetchone()
            return self.send(200, public(r)) if r else self.send(404, {'error': 'Invoice not found.'})
        if self.path == '/api/me':
            w = self.who()
            if not w:
                return self.send(401, {'error': 'API key required.'})
            if w == 'owner':
                return self.send(200, {'role': 'owner'})
            return self.send(200, {'role': 'merchant', 'name': w['name'], 'payoutAddress': w['payout'], 'maxInvoice': w['max_sats'] / COIN})
        if self.path == '/api/merchants':
            if self.who() != 'owner':
                return self.send(401, {'error': 'Owner key required.'})
            rows = C.execute('''SELECT m.*, COUNT(i.id) n, COALESCE(SUM(CASE WHEN i.forward_txid IS NOT NULL THEN i.received END),0) fwd
                                FROM merchants m LEFT JOIN invoices i ON i.merchant_id=m.id GROUP BY m.id ORDER BY m.id DESC''').fetchall()
            return self.send(200, {'merchants': [{'id': r['id'], 'name': r['name'], 'payoutAddress': r['payout'], 'maxInvoice': r['max_sats'] / COIN,
                                                  'active': bool(r['active']), 'created': r['created'], 'invoices': r['n'], 'forwarded': r['fwd'] / COIN} for r in rows]})
        if self.path.startswith('/api/invoices'):
            w = self.who()
            if not w:
                return self.send(401, {'error': 'API key required.'})
            if w == 'owner':
                rows = C.execute('SELECT * FROM invoices ORDER BY created DESC LIMIT 100').fetchall()
            else:
                rows = C.execute('SELECT * FROM invoices WHERE merchant_id=? ORDER BY created DESC LIMIT 100', (w['id'],)).fetchall()
            return self.send(200, {'invoices': [public(r) for r in rows]})
        self.send(404, {'error': 'not found'})

    def do_POST(self):
        w = self.who()
        if not w:
            return self.send(401, {'error': 'API key required.'})
        m = re.fullmatch(r'/api/merchants/(\d+)/(disable|enable)', self.path)
        if m:
            if w != 'owner':
                return self.send(401, {'error': 'Owner key required.'})
            C.execute('UPDATE merchants SET active=? WHERE id=?', (1 if m.group(2) == 'enable' else 0, int(m.group(1))))
            return self.send(200, {'ok': True})
        if self.path == '/api/merchants':
            if w != 'owner':
                return self.send(401, {'error': 'Owner key required.'})
            if not ALLOW_MERCHANTS:
                return self.send(410, {'error': 'Hosted merchant accounts are discontinued. Run your own Pay with XCL server instead: https://github.com/projectxcel/projectxcl/blob/master/contrib/xcl-ops/pay/SELF-HOSTING.md'})
            try:
                b = self.body()
                name = clean(b.get('name'), 80).strip()
                payout = str(b.get('payoutAddress', '')).strip()
                if not name:
                    raise ValueError('name is required')
                if not re.fullmatch(r'[A-Za-z0-9]{26,90}', payout) or not rpc('validateaddress', [payout]).get('isvalid'):
                    raise ValueError('payoutAddress must be a valid XCL address')
                if verify(payout).get('official'):
                    raise ValueError('payoutAddress must be the merchant\'s own wallet, not an XCL service address')
                max_x = Decimal(str(b.get('maxInvoice', 10000)))
                if not 0 < max_x <= 100000:
                    raise ValueError('maxInvoice must be between 0 and 100,000 XCL')
                key = 'xclm_' + secrets.token_urlsafe(24)
                hook_secret = 'whsec_' + secrets.token_urlsafe(24)
                C.execute('INSERT INTO merchants(name,key_hash,hook_secret,payout,max_sats,created) VALUES(?,?,?,?,?,?)',
                          (name, hashlib.sha256(key.encode()).hexdigest(), hook_secret, payout, int(max_x * COIN), int(time.time())))
                return self.send(201, {'name': name, 'apiKey': key, 'webhookSecret': hook_secret, 'payoutAddress': payout,
                                       'maxInvoice': float(max_x), 'note': 'Shown once. Send both to the merchant privately.'})
            except ValueError as e:
                return self.send(400, {'error': str(e)})
        if self.path != '/api/invoices':
            return self.send(404, {'error': 'not found'})
        try:
            with lock:
                return self.send(201, create(self.body(), None if w == 'owner' else w))
        except ValueError as e:
            return self.send(400, {'error': str(e)})
        except Exception as e:
            print('create error', e, flush=True)
            return self.send(503, {'error': 'Could not create the invoice right now.'})


if __name__ == '__main__':
    threading.Thread(target=watch, daemon=True).start()
    ThreadingHTTPServer(('127.0.0.1', 4200), H).serve_forever()
