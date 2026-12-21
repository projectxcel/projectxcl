#!/usr/bin/env python3
"""XCL uptime monitor. Runs every 5 minutes from cron on xcl-pool and sends Telegram
alerts through @XCLTIPBOT to the admin chat when something breaks or recovers.

  monitor.py           run all checks, alert on changes
  monitor.py --test    send a test message
  monitor.py --status  print every check without alerting

Settings: /root/monitor/config.json  {"chat_id": "...", "repeat_minutes": 120}
Bot token: TELEGRAM_TOKEN from /root/tipbot/secrets.env (never printed).
"""
import json, os, socket, subprocess, sys, time, urllib.parse, urllib.request

HOME = '/root/monitor'
CFG = json.load(open(HOME + '/config.json'))
STATE_FILE = HOME + '/state.json'
REPEAT = int(CFG.get('repeat_minutes', 120)) * 60
CLI = ['projectxcl-cli', '-conf=/root/.projectxcl/projectxcl.conf']


def token():
    for line in open('/root/tipbot/secrets.env'):
        if line.startswith('TELEGRAM_TOKEN='):
            return line.split('=', 1)[1].strip().strip('"').strip("'")
    raise SystemExit('TELEGRAM_TOKEN not found')


def send(text):
    data = urllib.parse.urlencode({'chat_id': CFG['chat_id'], 'text': text, 'disable_web_page_preview': 'true'}).encode()
    urllib.request.urlopen('https://api.telegram.org/bot%s/sendMessage' % token(), data, timeout=20).read()


def http(url, expect=200, contains=None, timeout=15):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (XCL uptime monitor)'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        body = r.read(200000).decode('utf-8', 'replace')
        if r.status != expect:
            raise Exception('HTTP %s' % r.status)
        if contains and contains not in body:
            raise Exception('unexpected response')
        return body


def tcp(host, port):
    socket.create_connection((host, port), timeout=10).close()


def service(name):
    out = subprocess.run(['systemctl', 'is-active', name], capture_output=True, text=True).stdout.strip()
    if out != 'active':
        raise Exception(out or 'not running')


def cli(*args):
    return subprocess.run(CLI + list(args), capture_output=True, text=True, timeout=30, check=True).stdout.strip()


def chain_moving(state):
    height = int(cli('getblockcount'))
    best = json.loads(cli('getblockheader', cli('getbestblockhash')))
    age = time.time() - best['time']
    if age > 30 * 60:
        raise Exception('no new block for %d minutes (height %d)' % (age // 60, height))
    peers = len(json.loads(cli('getpeerinfo')))
    if peers == 0:
        raise Exception('node has no peers')


def pool_payouts(state):
    out = subprocess.run(['docker', 'logs', '--since', '15m', 'miningcore'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout
    bad = [l for l in out.splitlines() if 'Daemon reports error' in l or ('Payout' in l and '[E]' in l)]
    if bad:
        raise Exception(bad[-1][-160:])


def stats_fresh(state):
    s = json.load(open('/var/www/community/data/stats.json'))
    age = time.time() - os.path.getmtime('/var/www/community/data/stats.json')
    if age > 20 * 60:
        raise Exception('stats.json is %d minutes old' % (age // 60))
    tb = s.get('tipbot', {})
    if tb and tb.get('held', 0) + 1e-8 < tb.get('owed', 0):
        raise Exception('tip bot holds %.4f XCL but owes %.4f' % (tb['held'], tb['owed']))


CHECKS = [
    ('XCL node is getting blocks', chain_moving),
    ('Pool stratum (port 3333)', lambda s: tcp('127.0.0.1', 3333)),
    ('Pool API', lambda s: http('http://127.0.0.1:4000/api/pools', contains='"xcl"')),
    ('Pool payouts', pool_payouts),
    ('Faucet service', lambda s: (service('xcl-faucet'), http('http://127.0.0.1:4100/api/info'))),
    ('Tip bot (Telegram)', lambda s: service('xcl-tipbot-telegram')),
    ('Tip bot (Discord)', lambda s: service('xcl-tipbot-discord')),
    ('Tip bot deposits scanner', lambda s: service('xcl-tipbot-scanner')),
    ('Pay with XCL', lambda s: (service('xcl-pay'), http('https://pay.projectxcl.com/api/verify/x'))),
    ('Transparency data', stats_fresh),
    ('projectxcl.com', lambda s: http('https://projectxcl.com/', contains='Project Excelsior')),
    ('pool.projectxcl.com', lambda s: http('https://pool.projectxcl.com/')),
    ('faucet.projectxcl.com', lambda s: http('https://faucet.projectxcl.com/')),
    ('community.projectxcl.com', lambda s: http('https://community.projectxcl.com/')),
    ('XCL explorer', lambda s: http('https://explorer.projectxcl.com/api/getblockcount')),
    ('Explorer index up to date', lambda s: explorer_index_fresh()),
    ('Bridge / wallet API', lambda s: http('https://bridgecall.projectxcl.com/v1/health', contains='"ok":true')),
    ('Bridge deposits paused (plan)', lambda s: bridge_deposits_paused()),
    ('Bridge releases not paused', lambda s: bridge_releases_not_paused()),
    ('wXCL fully backed', lambda s: wxcl_backed()),
    ('ChaosSnail RPC', lambda s: rpc_chaos()),
]


def explorer_index_fresh():
    # The explorer's transaction list comes from its own index, which can get stuck
    # (for example after its node restarts) while the block height still looks right.
    data = json.loads(http('https://explorer.projectxcl.com/ext/getlasttxsajax/0?draw=1&start=0&length=1'))
    indexed = int(data['data'][0][0])
    height = int(cli('getblockcount'))
    if height - indexed > 10:
        raise Exception(f'explorer index is at block {indexed}, chain is at {height}. On the explorer server: '
                        'cd /root/explorer && cat tmp/index.pid, check that process, then run /root/explorer-sync.sh')


def bridge_deposits_paused():
    # Since Dec 21 2026 new XCL -> wXCL deposits are paused on purpose (custody wind-down);
    # redemptions stay open. Alert if minting is ever switched back on by accident.
    h = json.loads(http('https://bridgecall.projectxcl.com/v1/health'))
    if not h.get('bridgePaused'):
        raise Exception('bridge minting is ON but deposits are meant to be paused. '
                        'On xclnode: cd /opt/chaos-snail-backend && node approve.js --pause')


def bridge_not_paused(state):
    h = json.loads(http('https://bridgecall.projectxcl.com/v1/health'))
    if h.get('bridgePaused'):
        raise Exception('the bridge paused itself (possible chain reorg). On xclnode: cd /opt/chaos-snail-backend && node approve.js')


def bridge_releases_not_paused():
    h = json.loads(http('https://bridgecall.projectxcl.com/v1/health'))
    if h.get('releasesPaused'):
        raise Exception('XCL releases are paused: ' + str(h.get('releasesPausedReason') or '')[:200] +
                        '. If it mentions an unbacked mint, treat it as a possible key leak. '
                        'On xclnode: cd /opt/chaos-snail-backend && node release-tools.js')


def wxcl_backed():
    r = json.loads(http('https://community.projectxcl.com/data/stats.json'))['bridge']
    if float(r['wxcl']) > float(r['xcl']) + 1:
        raise Exception(f"wXCL supply {r['wxcl']} is above the XCL reserve {r['xcl']}")


def rpc_chaos():
    req = urllib.request.Request('https://rpc.chaossnail.com', data=json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': 'eth_blockNumber', 'params': []}).encode(),
                                 headers={'content-type': 'application/json', 'User-Agent': 'XCL uptime monitor'})
    r = json.loads(urllib.request.urlopen(req, timeout=15).read())
    if 'result' not in r:
        raise Exception('no result')


def main():
    if '--test' in sys.argv:
        send('XCL monitor test: alerts are working.')
        print('sent')
        return
    try:
        state = json.load(open(STATE_FILE))
    except Exception:
        state = {}
    now = time.time()
    msgs = []
    for name, fn in CHECKS:
        try:
            fn(state)
            err = None
        except Exception as e:
            err = str(e)[:200] or e.__class__.__name__
        prev = state.get(name, {})
        if '--status' in sys.argv:
            print(('OK    ' if not err else 'FAIL  ') + name + ('' if not err else ': ' + err))
            continue
        if err:
            # Only alert after two failed runs in a row, then repeat every REPEAT seconds.
            fails = prev.get('fails', 0) + 1
            last = prev.get('alerted', 0)
            if fails >= 2 and (not last or now - last >= REPEAT):
                msgs.append('🔴 DOWN: %s\n%s' % (name, err))
                last = now
            state[name] = {'fails': fails, 'alerted': last, 'since': prev.get('since') or now}
        else:
            if prev.get('alerted'):
                mins = int((now - prev.get('since', now)) // 60)
                msgs.append('🟢 RECOVERED: %s (was down about %d min)' % (name, mins))
            state[name] = {'fails': 0}
    if '--status' in sys.argv:
        return
    json.dump(state, open(STATE_FILE, 'w'))
    if msgs:
        send('XCL monitor\n\n' + '\n\n'.join(msgs))


if __name__ == '__main__':
    main()
