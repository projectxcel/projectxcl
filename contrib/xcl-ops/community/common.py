"""Shared helpers for the XCL community programs (pool server)."""
import base64, json, os, subprocess, urllib.request, urllib.error

CONF = '/root/.projectxcl/projectxcl.conf'
DATA = '/var/www/community/data'
HOME = '/root/community'


def _creds():
    c = {}
    for line in open(CONF):
        line = line.strip()
        if '=' in line and not line.startswith('#'):
            k, v = line.split('=', 1)
            c[k.strip()] = v.strip()
    return c['rpcuser'], c['rpcpassword'], int(c.get('rpcport', 9332))


def rpc(method, params=None, wallet=None, timeout=120):
    user, pw, port = _creds()
    url = 'http://127.0.0.1:%d/' % port + ('wallet/%s' % wallet if wallet else '')
    body = json.dumps({'jsonrpc': '1.0', 'id': 'c', 'method': method, 'params': params or []}).encode()
    auth = base64.b64encode(('%s:%s' % (user, pw)).encode()).decode()
    req = urllib.request.Request(url, data=body, headers={'Content-Type': 'application/json', 'Authorization': 'Basic ' + auth})
    try:
        r = json.load(urllib.request.urlopen(req, timeout=timeout))
    except urllib.error.HTTPError as e:
        r = json.load(e)
    if r.get('error'):
        raise RuntimeError('%s: %s' % (method, r['error']))
    return r['result']


def load(path, default):
    try:
        with open(path) as f:
            return json.load(f)
    except Exception:
        return default


def save(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + '.tmp'
    with open(tmp, 'w') as f:
        json.dump(obj, f, indent=1)
    os.replace(tmp, path)


def psql(sql):
    """Run a read-only query against the Miningcore database; returns rows of strings."""
    pw = open('/root/pool-secrets/db.pass').read().strip()
    out = subprocess.run(['psql', '-h', '127.0.0.1', '-U', 'miningcore', '-d', 'miningcore', '-At', '-F', '|', '-c', sql],
                         env={'PGPASSWORD': pw, 'PATH': '/usr/bin:/bin'}, capture_output=True, text=True, check=True)
    return [line.split('|') for line in out.stdout.strip().splitlines() if line]


def append_ledger(entry):
    path = DATA + '/ledger.json'
    led = load(path, {'entries': []})
    led['entries'].append(entry)
    save(path, led)
