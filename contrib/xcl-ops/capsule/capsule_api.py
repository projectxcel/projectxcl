#!/usr/bin/env python3
"""XCL 2027 Time Capsule: collects short messages until 2027-01-01 00:00 UTC.

Only a fingerprint (Merkle root) of all messages goes on the XCL chain (see seal.py).
Messages stay here, unpublished, until the capsule opens on 2028-01-01.

Runs on 127.0.0.1:8796 behind nginx (community.projectxcl.com/capsule/...).
"""
import hashlib, hmac, html, io, json, os, re, secrets, sqlite3, threading, time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

HOME = os.environ.get('CAPSULE_HOME', '/root/capsule')
DB = os.path.join(HOME, 'capsule.db')
SEALED = os.path.join(HOME, 'sealed.json')          # written by seal.py
SECRET_FILE = os.path.join(HOME, 'ip.secret')
PORT = int(os.environ.get('CAPSULE_PORT', '8796'))
SITE = os.environ.get('CAPSULE_SITE', 'https://community.projectxcl.com')
EXPLORER = 'https://explorer.projectxcl.com'

CLOSES = datetime(2027, 1, 1, 0, 0, 0, tzinfo=timezone.utc)
OPENS = datetime(2028, 1, 1, 0, 0, 0, tzinfo=timezone.utc)
TAG = 'xcl-capsule-2027'
MAX_MSG, MAX_NAME, MAX_TOTAL = 280, 32, 50000
PER_HOUR, PER_DAY = 5, 20

LOCK = threading.Lock()
os.makedirs(HOME, exist_ok=True)


def now():
    return datetime.now(timezone.utc)


def db():
    c = sqlite3.connect(DB, timeout=30)
    c.row_factory = sqlite3.Row
    return c


def init():
    with db() as c:
        c.execute('''CREATE TABLE IF NOT EXISTS messages(
            n INTEGER PRIMARY KEY AUTOINCREMENT, id TEXT UNIQUE NOT NULL, salt TEXT NOT NULL,
            name TEXT NOT NULL, message TEXT NOT NULL, leaf TEXT NOT NULL,
            created INTEGER NOT NULL, iph TEXT, hidden INTEGER NOT NULL DEFAULT 0)''')
        c.execute('CREATE INDEX IF NOT EXISTS m_iph ON messages(iph, created)')
    if not os.path.exists(SECRET_FILE):
        with open(SECRET_FILE, 'w') as f:
            f.write(secrets.token_hex(32))
        os.chmod(SECRET_FILE, 0o600)


def ip_hash(ip):
    key = open(SECRET_FILE).read().strip().encode()
    return hmac.new(key, ip.encode(), hashlib.sha256).hexdigest()[:32]


def leaf_of(id_, salt, name, message):
    # The leaf commits to the message without revealing it: the random salt stays private
    # to the sender (on their receipt) until the capsule opens.
    data = '|'.join([TAG, id_, salt, name, message]).encode('utf-8')
    return hashlib.sha256(data).hexdigest()


def clean(s, limit):
    s = (s or '').replace('\r\n', '\n').replace('\r', '\n')
    s = ''.join(ch for ch in s if ch == '\n' or (ord(ch) >= 32 and ord(ch) != 127))
    s = re.sub(r'\n{3,}', '\n\n', s).strip()
    return s if len(s) <= limit else None


def sealed():
    try:
        with open(SEALED) as f:
            return json.load(f)
    except Exception:
        return None


def count():
    with db() as c:
        return c.execute('SELECT COUNT(*) FROM messages').fetchone()[0]


def status():
    s = sealed()
    return {
        'count': count(),
        'closesAt': CLOSES.isoformat().replace('+00:00', 'Z'),
        'opensAt': OPENS.isoformat().replace('+00:00', 'Z'),
        'open': now() < CLOSES and not s,
        'revealed': now() >= OPENS,
        'sealed': ({k: s.get(k) for k in ('root', 'txid', 'block', 'blockTime', 'count')} if s else None),
        'serverTime': now().isoformat().replace('+00:00', 'Z'),
    }


def seal_message(ip, body):
    if now() >= CLOSES or sealed():
        return 403, {'error': 'The capsule is closed. It was sealed as 2027 began and opens on January 1, 2028.'}
    msg = clean(body.get('message'), MAX_MSG)
    name = clean(body.get('name'), MAX_NAME)
    if not msg:
        return 400, {'error': 'Write a message of 1 to %d characters.' % MAX_MSG}
    if name is None:
        return 400, {'error': 'Keep the name to %d characters or fewer.' % MAX_NAME}
    name = name.replace('\n', ' ')
    iph = ip_hash(ip)
    t = int(time.time())
    with LOCK, db() as c:
        if c.execute('SELECT COUNT(*) FROM messages').fetchone()[0] >= MAX_TOTAL:
            return 403, {'error': 'The capsule is full.'}
        h = c.execute('SELECT COUNT(*) FROM messages WHERE iph=? AND created>?', (iph, t - 3600)).fetchone()[0]
        d = c.execute('SELECT COUNT(*) FROM messages WHERE iph=? AND created>?', (iph, t - 86400)).fetchone()[0]
        if h >= PER_HOUR or d >= PER_DAY:
            return 429, {'error': 'That\'s a lot of messages from one connection. Please try again later.'}
        for _ in range(5):
            id_ = secrets.token_hex(4)
            if not c.execute('SELECT 1 FROM messages WHERE id=?', (id_,)).fetchone():
                break
        salt = secrets.token_hex(16)
        leaf = leaf_of(id_, salt, name, msg)
        cur = c.execute('INSERT INTO messages(id,salt,name,message,leaf,created,iph) VALUES (?,?,?,?,?,?,?)',
                        (id_, salt, name, msg, leaf, t, iph))
        n = cur.lastrowid
    return 200, {'id': id_, 'number': n, 'salt': salt, 'leaf': leaf, 'name': name, 'message': msg,
                 'created': t, 'receiptUrl': '%s/capsule/r/%s' % (SITE, id_)}


def receipt(id_):
    with db() as c:
        r = c.execute('SELECT n,id,leaf,created,name,message,hidden FROM messages WHERE id=?', (id_,)).fetchone()
    if not r:
        return 404, {'error': 'No sealed message with that receipt number.'}
    out = {'id': r['id'], 'number': r['n'], 'leaf': r['leaf'], 'created': r['created']}
    s = sealed()
    if s:
        out['sealed'] = {k: s.get(k) for k in ('root', 'txid', 'block', 'blockTime', 'count')}
        out['proof'] = (s.get('proofs') or {}).get(r['id'])
    if now() >= OPENS and not r['hidden']:
        out['name'], out['message'] = r['name'], r['message']
    return 200, out


def messages(page):
    if now() < OPENS:
        return 403, {'error': 'The capsule opens on January 1, 2028.'}
    with db() as c:
        rows = c.execute('SELECT n,id,name,message,created FROM messages WHERE hidden=0 ORDER BY n LIMIT 100 OFFSET ?',
                         (max(0, page) * 100,)).fetchall()
    return 200, {'page': page, 'messages': [dict(r) for r in rows]}


# ---------- share card (PNG for link previews, SVG fallback) ----------

FONT_B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FONT_R = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
LOGO = os.environ.get('CAPSULE_LOGO', '/var/www/community/capsule/logo.png')


def card_png(number, block):
    from PIL import Image, ImageDraw, ImageFont
    W, H = 1200, 630
    im = Image.new('RGB', (W, H), (2, 13, 42))
    glow = Image.new('RGB', (W, H), (2, 13, 42))
    gd = ImageDraw.Draw(glow)
    for r in range(520, 0, -8):
        a = int(40 * (1 - r / 520))
        gd.ellipse((W - 200 - r, -160 - r, W - 200 + r, -160 + r), fill=(2 + a // 3, 13 + a, 42 + a * 2))
    im = Image.blend(im, glow, 1.0)
    d = ImageDraw.Draw(im)
    fb = lambda s: ImageFont.truetype(FONT_B, s)
    fr = lambda s: ImageFont.truetype(FONT_R, s)
    try:
        logo = Image.open(LOGO).convert('RGBA').resize((96, 96))
        im.paste(logo, (70, 64), logo)
    except Exception:
        pass
    d.text((186, 78), 'XCL 2027 TIME CAPSULE', font=fb(30), fill=(0, 240, 255))
    d.text((186, 120), 'Project Excelsior', font=fr(24), fill=(143, 166, 207))
    d.text((70, 215), 'My message is sealed' if block else 'My message goes into', font=fb(64), fill=(232, 241, 255))
    d.text((70, 295), 'in the XCL blockchain.' if block else 'the XCL blockchain.', font=fb(64), fill=(232, 241, 255))
    line = ('Sealed in block #{:,}'.format(block) if block else 'Sealed as 2027 begins') + '  \u00b7  Message #{:,}'.format(number)
    d.text((70, 405), line, font=fr(34), fill=(18, 168, 255))
    d.text((70, 455), 'Opens January 1, 2028', font=fr(34), fill=(143, 166, 207))
    d.line((70, 535, W - 70, 535), fill=(30, 60, 120), width=2)
    d.text((70, 555), 'Add yours: community.projectxcl.com/capsule', font=fb(28), fill=(232, 241, 255))
    buf = io.BytesIO()
    im.save(buf, 'PNG')
    return buf.getvalue()


def card_svg(number, block):
    line = ('Sealed in block #{:,}'.format(block) if block else 'Sealed as 2027 begins') + ' \u00b7 Message #{:,}'.format(number)
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">'
            '<rect width="1200" height="630" fill="#020d2a"/>'
            '<text x="70" y="110" fill="#00f0ff" font-family="Inter,Arial" font-weight="800" font-size="30">XCL 2027 TIME CAPSULE</text>'
            '<text x="70" y="270" fill="#e8f1ff" font-family="Inter,Arial" font-weight="800" font-size="64">%s</text>'
            '<text x="70" y="350" fill="#e8f1ff" font-family="Inter,Arial" font-weight="800" font-size="64">%s</text>'
            '<text x="70" y="440" fill="#12a8ff" font-family="Inter,Arial" font-size="34">%s</text>'
            '<text x="70" y="490" fill="#8fa6cf" font-family="Inter,Arial" font-size="34">Opens January 1, 2028</text>'
            '<text x="70" y="590" fill="#e8f1ff" font-family="Inter,Arial" font-weight="800" font-size="28">Add yours: community.projectxcl.com/capsule</text>'
            '</svg>') % (('My message is sealed', 'in the XCL blockchain.') if block else ('My message goes into', 'the XCL blockchain.')) + (html.escape(line),)


def receipt_page(id_):
    code, r = receipt(id_)
    if code != 200:
        return None
    done = bool(r.get('sealed'))
    title = 'My message is sealed in the XCL 2027 Time Capsule' if done else 'My message goes into the XCL 2027 Time Capsule'
    desc = ('A message sealed in the XCL blockchain as 2027 began.' if done else 'A message sealed into the XCL blockchain as 2027 begins.') + ' It opens on January 1, 2028. Add yours before midnight UTC on December 31.' * (not done) + (' It opens on January 1, 2028.' if done else '')
    img = '%s/capsule/card/%s.png' % (SITE, html.escape(id_))
    url = '%s/capsule/r/%s' % (SITE, html.escape(id_))
    dest = '/capsule/?r=%s' % html.escape(id_)
    return ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>%s</title>'
            '<meta name="description" content="%s">'
            '<meta property="og:type" content="website"><meta property="og:title" content="%s">'
            '<meta property="og:description" content="%s"><meta property="og:image" content="%s">'
            '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
            '<meta property="og:url" content="%s"><meta name="twitter:card" content="summary_large_image">'
            '<meta name="twitter:title" content="%s"><meta name="twitter:description" content="%s">'
            '<meta name="twitter:image" content="%s"><meta http-equiv="refresh" content="0;url=%s"></head>'
            '<body><a href="%s">Open the receipt</a></body></html>') % (
        title, desc, title, desc, img, url, title, desc, img, dest, dest)


class H(BaseHTTPRequestHandler):
    server_version = 'capsule/1'

    def log_message(self, *a):
        pass

    def ip(self):
        return self.headers.get('X-Real-IP') or self.client_address[0]

    def send(self, code, body, ctype='application/json', cache='no-store'):
        if isinstance(body, (dict, list)):
            body = json.dumps(body).encode()
        elif isinstance(body, str):
            body = body.encode()
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', cache)
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u = urlparse(self.path)
        p = u.path
        if p == '/capsule/api/status':
            return self.send(200, status())
        m = re.fullmatch(r'/capsule/api/receipt/([0-9a-f]{8})', p)
        if m:
            return self.send(*receipt(m.group(1)))
        if p == '/capsule/api/messages':
            q = parse_qs(u.query)
            try:
                page = int((q.get('page') or ['0'])[0])
            except ValueError:
                page = 0
            return self.send(*messages(page))
        m = re.fullmatch(r'/capsule/card/([0-9a-f]{8})\.(png|svg)', p)
        if m:
            code, r = receipt(m.group(1))
            if code != 200:
                return self.send(404, {'error': 'not found'})
            block = (r.get('sealed') or {}).get('block')
            if m.group(2) == 'png':
                try:
                    return self.send(200, card_png(r['number'], block), 'image/png', 'public, max-age=300')
                except Exception:
                    pass
            return self.send(200, card_svg(r['number'], block), 'image/svg+xml', 'public, max-age=300')
        m = re.fullmatch(r'/capsule/r/([0-9a-f]{8})/?', p)
        if m:
            page = receipt_page(m.group(1))
            if page:
                return self.send(200, page, 'text/html; charset=utf-8', 'public, max-age=300')
            return self._redirect('/capsule/')
        return self.send(404, {'error': 'not found'})

    def _redirect(self, to):
        self.send_response(302)
        self.send_header('Location', to)
        self.send_header('Content-Length', '0')
        self.end_headers()

    def do_POST(self):
        if urlparse(self.path).path != '/capsule/api/seal':
            return self.send(404, {'error': 'not found'})
        if self.headers.get('X-Capsule') != '1':
            return self.send(403, {'error': 'forbidden'})
        try:
            n = int(self.headers.get('Content-Length') or 0)
            if n > 4096:
                return self.send(413, {'error': 'too large'})
            body = json.loads(self.rfile.read(n) or b'{}')
        except Exception:
            return self.send(400, {'error': 'bad request'})
        return self.send(*seal_message(self.ip(), body))


if __name__ == '__main__':
    init()
    ThreadingHTTPServer(('127.0.0.1', PORT), H).serve_forever()
