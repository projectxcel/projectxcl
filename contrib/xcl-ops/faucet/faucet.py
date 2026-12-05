#!/usr/bin/env python3
"""XCL faucet for faucet.projectxcl.com.

Pays a small amount of XCL from the community wallet. A claim needs a fresh
proof-of-work challenge solved in the browser (no third-party captcha), and is
limited per address, per IP and by a daily total. Listens on 127.0.0.1:4100
behind nginx, which passes the visitor IP in X-Real-IP.
"""
import datetime as dt, hashlib, hmac, json, os, secrets, sys, threading, time
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

sys.path.insert(0, '/root/community')
from common import rpc, load, save

DATA = '/root/faucet/data'
STATE = DATA + '/state.json'
CFG = load('/root/faucet/config.json', {})
AMOUNT = float(CFG.get('amount', 2))
DAILY_CAP = float(CFG.get('dailyCap', 200))
COOLDOWN = int(CFG.get('cooldownHours', 24)) * 3600
BITS = int(CFG.get('powBits', 18))
CH_TTL = 600
SECRET_PATH = DATA + '/secret'
os.makedirs(DATA, exist_ok=True)
if not os.path.exists(SECRET_PATH):
    with open(SECRET_PATH, 'w') as f:
        f.write(secrets.token_hex(32))
    os.chmod(SECRET_PATH, 0o600)
SECRET = open(SECRET_PATH).read().strip().encode()
lock = threading.Lock()
state = load(STATE, {'addr': {}, 'ip': {}, 'used': {}, 'days': {}, 'totalPaid': 0, 'claims': 0, 'recent': []})


def sign(salt, exp):
    return hmac.new(SECRET, ('%s|%d' % (salt, exp)).encode(), hashlib.sha256).hexdigest()


def leading_zero_bits(h):
    n = 0
    for byte in h:
        if byte == 0:
            n += 8
            continue
        n += 8 - byte.bit_length()
        break
    return n


def prune(now):
    for k in ('addr', 'ip'):
        state[k] = {a: t for a, t in state[k].items() if now - t < COOLDOWN}
    state['used'] = {s: e for s, e in state['used'].items() if e > now}
    today = dt.datetime.utcfromtimestamp(now).strftime('%Y-%m-%d')
    state['days'] = {d: v for d, v in state['days'].items() if d >= (dt.datetime.utcfromtimestamp(now) - dt.timedelta(days=7)).strftime('%Y-%m-%d')}
    return today


class H(BaseHTTPRequestHandler):
    server_version = 'xcl-faucet'

    def log_message(self, fmt, *args):
        sys.stderr.write('%s %s\n' % (self.headers.get('X-Real-IP', '-'), fmt % args))

    def send(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        now = int(time.time())
        if self.path == '/api/challenge':
            salt = secrets.token_hex(16)
            exp = now + CH_TTL
            return self.send(200, {'salt': salt, 'exp': exp, 'sig': sign(salt, exp), 'bits': BITS})
        if self.path == '/api/info':
            with lock:
                today = prune(now)
                paid_today = state['days'].get(today, 0)
            try:
                bal = rpc('getbalances', wallet='community')['mine']['trusted']
            except Exception:
                bal = None
            return self.send(200, {'amount': AMOUNT, 'dailyCap': DAILY_CAP, 'paidToday': paid_today, 'cooldownHours': COOLDOWN // 3600,
                                   'walletBalance': bal, 'totalPaid': state['totalPaid'], 'claims': state['claims'],
                                   'recent': state['recent'][-10:][::-1]})
        self.send(404, {'error': 'not found'})

    def do_POST(self):
        if self.path != '/api/claim':
            return self.send(404, {'error': 'not found'})
        now = int(time.time())
        ip = self.headers.get('X-Real-IP', self.client_address[0])
        try:
            n = int(self.headers.get('Content-Length', '0'))
            if n > 2000:
                raise ValueError
            req = json.loads(self.rfile.read(n))
            address = str(req['address']).strip()
            salt, exp, sig, nonce = str(req['salt']), int(req['exp']), str(req['sig']), str(req['nonce'])
        except Exception:
            return self.send(400, {'error': 'Bad request.'})
        if len(address) > 100 or len(nonce) > 32 or not hmac.compare_digest(sig, sign(salt, exp)) or exp < now:
            return self.send(400, {'error': 'The challenge expired. Please try again.'})
        digest = hashlib.sha256(('%s:%s:%s' % (salt, address, nonce)).encode()).digest()
        if leading_zero_bits(digest) < BITS:
            return self.send(400, {'error': 'Proof of work did not check out. Please try again.'})
        try:
            if not rpc('validateaddress', [address]).get('isvalid'):
                return self.send(400, {'error': 'That is not a valid XCL address.'})
        except Exception:
            return self.send(503, {'error': 'The XCL node is not reachable right now. Try again soon.'})
        with lock:
            today = prune(now)
            if salt in state['used']:
                return self.send(400, {'error': 'This challenge was already used.'})
            if address in state['addr']:
                wait = (state['addr'][address] + COOLDOWN - now) // 60
                return self.send(429, {'error': 'This address already claimed. Try again in about %d h %d min.' % (wait // 60, wait % 60)})
            if ip in state['ip']:
                wait = (state['ip'][ip] + COOLDOWN - now) // 60
                return self.send(429, {'error': 'Someone on your network already claimed. Try again in about %d h %d min.' % (wait // 60, wait % 60)})
            if state['days'].get(today, 0) + AMOUNT > DAILY_CAP:
                return self.send(429, {'error': "Today's faucet budget is used up. It resets at midnight UTC."})
            state['used'][salt] = exp
            try:
                txid = rpc('sendtoaddress', [address, AMOUNT, 'faucet'], wallet='community')
            except Exception as e:
                save(STATE, state)
                msg = 'The faucet wallet is empty right now.' if 'Insufficient' in str(e) else 'Sending failed. Please try again later.'
                return self.send(503, {'error': msg})
            state['addr'][address] = now
            if address not in state.setdefault('everPaid', []):
                state['everPaid'].append(address)
            state['ip'][ip] = now
            state['days'][today] = round(state['days'].get(today, 0) + AMOUNT, 8)
            state['totalPaid'] = round(state['totalPaid'] + AMOUNT, 8)
            state['claims'] += 1
            state['recent'] = (state['recent'] + [{'address': address[:10] + '…' + address[-6:], 'amount': AMOUNT, 'txid': txid, 'at': now}])[-50:]
            save(STATE, state)
        self.send(200, {'ok': True, 'amount': AMOUNT, 'txid': txid})


if __name__ == '__main__':
    ThreadingHTTPServer(('127.0.0.1', 4100), H).serve_forever()
