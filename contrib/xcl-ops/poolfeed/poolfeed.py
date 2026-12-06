#!/usr/bin/env python3
"""Public pool stats feed for directories (MiningBoard format, miningboard-pool-v1).

Writes, once a minute from cron:
  /var/www/pool/feed/xcl.json    per-coin stats  -> https://pool.projectxcl.com/feed/xcl.json
  /var/www/pool/feed/index.json  pool manifest   -> https://pool.projectxcl.com/feed/index.json
All hashrates are raw H/s. Data comes from the local Miningcore API.
"""
import datetime as dt, json, os, urllib.request

API = 'http://127.0.0.1:4000/api/pools/xcl'
OUT = '/var/www/pool/feed'
BASE = 'https://pool.projectxcl.com'


def get(url):
    with urllib.request.urlopen(url, timeout=15) as r:
        return json.loads(r.read())


def iso(t):
    return t.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def write(name, obj):
    os.makedirs(OUT, exist_ok=True)
    tmp = os.path.join(OUT, '.' + name + '.tmp')
    with open(tmp, 'w') as f:
        json.dump(obj, f, indent=1)
    os.chmod(tmp, 0o644)
    os.replace(tmp, os.path.join(OUT, name))


def main():
    now = dt.datetime.now(dt.timezone.utc)
    p = get(API)['pool']
    ps, ns, pp = p.get('poolStats', {}), p.get('networkStats', {}), p.get('paymentProcessing', {})
    cutoff = now - dt.timedelta(hours=24)
    recent = []
    for page in range(20):
        blocks = get(API + '/blocks?page=%d&pageSize=500' % page)
        fresh = [b for b in blocks if dt.datetime.fromisoformat(b['created'].replace('Z', '+00:00')) >= cutoff]
        recent += fresh
        if len(fresh) < len(blocks) or len(blocks) < 500:
            break
    last = p.get('lastPoolBlockTime')

    stats = {
        'spec': 'miningboard-pool-v1',
        'coin': 'XCL',
        'algorithm': 'scrypt',
        'updated_at': iso(now),
        'pool': {
            'hashrate': float(ps.get('poolHashrate') or 0),
            'miners': int(ps.get('connectedMiners') or 0),
            'workers': int(ps.get('connectedWorkers') or ps.get('connectedMiners') or 0),
            'blocks_24h': len(recent),
            'fee_percent': float(p.get('poolFeePercent') or 0),
            'payout_scheme': (pp.get('payoutScheme') or 'PPLNS').upper(),
            'min_payout': float(pp.get('minimumPayment') or 1),
        },
        'network': {
            'height': int(ns.get('blockHeight') or 0),
            'hashrate': float(ns.get('networkHashrate') or 0),
            'difficulty': float(ns.get('networkDifficulty') or 0),
            'block_reward': 50,
            'block_time': 60,
        },
        'stratum': [
            {'url': 'stratum+tcp://pool.projectxcl.com:3333', 'region': 'US'},
            {'url': 'stratum+tcp://pool.projectxcl.com:3334', 'region': 'US'},
        ],
    }
    if last:
        stats['pool']['last_block_at'] = iso(dt.datetime.fromisoformat(last.replace('Z', '+00:00')))
    write('xcl.json', stats)
    write('index.json', {
        'spec': 'miningboard-pool-index-v1',
        'pool': {'name': 'Project XCL Pool', 'homepage': BASE + '/', 'fee_percent': stats['pool']['fee_percent']},
        'coins': [{'coin': 'XCL', 'stats_url': BASE + '/feed/xcl.json'}],
    })


if __name__ == '__main__':
    main()
