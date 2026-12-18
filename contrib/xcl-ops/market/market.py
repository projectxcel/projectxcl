#!/usr/bin/env python3
"""XCL market data for the projectxcl.com market box. Runs every 2 minutes on xcl-pool.

Sources (read-only):
- Live order books: the kdf-market observer node, which is connected to the public
  Gleec/Komodo DEX network (netid 6133). It holds no funds.
- Trades: swap stats the observer node records as a seed (from the day it started),
  plus trades-verified.json for earlier swaps checked by hand on both chains.
- USD: LTC/USD from CoinGecko, used to show XCL prices in dollars.

Writes /var/www/community/data/market.json.
"""
import datetime, glob, json, os, sqlite3, subprocess, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = '/var/www/community/data/market.json'
CONF = '/opt/kdf/market/MM2.json'
DBGLOB = '/opt/kdf/market/db/*/MM2.db'
XCL = ('XCL', 'XCL-segwit')
QUOTES = ('LTC', 'LTC-segwit', 'KMD', 'DOGE', 'BTC', 'BTC-segwit')


def rpc(method, **params):
    pw = json.load(open(CONF))['rpc_password']
    body = json.dumps(dict(userpass=pw, method=method, **params))
    r = subprocess.run(['docker', 'exec', '-i', 'kdf-market', 'curl', '-s', '--max-time', '60',
                        '-H', 'Content-Type: application/json', '--data-binary', '@-', 'http://127.0.0.1:7783'],
                       input=body.encode(), stdout=subprocess.PIPE, check=True)
    return json.loads(r.stdout)


def num(v):
    if isinstance(v, dict):  # some fields come as {"decimal": "..."}
        v = v.get('decimal', 0)
    return float(v or 0)


def usd_prices():
    try:
        u = 'https://api.coingecko.com/api/v3/simple/price?ids=litecoin,komodo,dogecoin,bitcoin&vs_currencies=usd'
        d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'xcl-market'}), timeout=20))
        p = {'LTC': d['litecoin']['usd'], 'KMD': d['komodo']['usd'], 'DOGE': d['dogecoin']['usd'], 'BTC': d['bitcoin']['usd']}
    except Exception:
        p = {}
    return p


def base(t):
    return t.replace('-segwit', '')


def books(usd):
    out, best_bid, best_ask = [], None, None
    for x in XCL:
        for q in QUOTES:
            try:
                d = rpc('orderbook', base=x, rel=q)
            except Exception:
                continue
            if d.get('error'):
                continue
            # price = q per 1 XCL; bids = buy XCL, asks = sell XCL
            def xcl_vol(o):
                # base_max_volume is always in the base coin (XCL); fall back to maxvolume for asks
                return num(o.get('base_max_volume') or o.get('maxvolume'))
            bids = [{'price': num(o.get('price')), 'xcl': num(o.get('base_max_volume')) or
                     num(o.get('maxvolume')) / max(num(o.get('price')), 1e-18)} for o in d.get('bids', [])]
            asks = [{'price': num(o.get('price')), 'xcl': xcl_vol(o)} for o in d.get('asks', [])]
            if not bids and not asks:
                continue
            u = usd.get(base(q))
            for side in (bids, asks):
                for o in side:
                    o['usd'] = round(o['price'] * u, 8) if u else None
            out.append({'pair': f'{x}/{q}', 'quote': base(q), 'bids': sorted(bids, key=lambda o: -o['price'])[:10],
                        'asks': sorted(asks, key=lambda o: o['price'])[:10]})
            for o in bids:
                if o['usd'] and (best_bid is None or o['usd'] > best_bid):
                    best_bid = o['usd']
            for o in asks:
                if o['usd'] and (best_ask is None or o['usd'] < best_ask):
                    best_ask = o['usd']
    return out, best_bid, best_ask


def observed_trades():
    trades = []
    for db in glob.glob(DBGLOB):
        try:
            con = sqlite3.connect(f'file:{db}?mode=ro', uri=True)
            cols = [r[1] for r in con.execute("PRAGMA table_info(stats_swaps)")]
            if not cols:
                continue
            for r in con.execute("SELECT * FROM stats_swaps WHERE is_success=1 AND (maker_coin LIKE 'XCL%' OR taker_coin LIKE 'XCL%')"):
                row = dict(zip(cols, r))
                mx = row['maker_coin'].startswith('XCL')
                xcl_amt = num(row['maker_amount'] if mx else row['taker_amount'])
                other = row['taker_coin'] if mx else row['maker_coin']
                other_amt = num(row['taker_amount'] if mx else row['maker_amount'])
                ts = row.get('finished_at') or row.get('started_at')
                trades.append({'uuid': row['uuid'], 'time': datetime.datetime.utcfromtimestamp(int(ts)).isoformat() + 'Z',
                               'xcl': xcl_amt, 'quote': base(other), 'quoteAmount': other_amt,
                               'side': 'sell' if mx else 'buy', 'source': 'observed'})
        except Exception:
            continue
    return trades


def main():
    usd = usd_prices()
    pairs, best_bid, best_ask = books(usd)
    trades = {t['uuid']: t for t in json.load(open(os.path.join(HERE, 'trades-verified.json')))}
    for t in observed_trades():
        trades.setdefault(t['uuid'], t)
    trades = sorted(trades.values(), key=lambda t: t['time'], reverse=True)
    for t in trades:
        t['price'] = t['quoteAmount'] / t['xcl'] if t['xcl'] else None  # quote per XCL
        u = usd.get(t['quote'])
        t['usd'] = round(t['price'] * u, 8) if (u and t['price']) else t.get('usdAtTrade')
    last = trades[0] if trades else None
    data = {
        'updatedAt': datetime.datetime.utcnow().replace(microsecond=0).isoformat() + 'Z',
        'last': last, 'bestBidUsd': best_bid, 'bestAskUsd': best_ask, 'pairs': pairs,
        'trades': trades[:20], 'tradeCount': len(trades), 'usd': usd,
        'note': 'Gleec/Komodo DEX atomic swaps. Order books are live; trades are those our observer '
                'node has seen since Dec 18 2026, plus earlier swaps verified on both chains.',
    }
    tmp = OUT + '.tmp'
    json.dump(data, open(tmp, 'w'))
    os.replace(tmp, OUT)


if __name__ == '__main__':
    main()
