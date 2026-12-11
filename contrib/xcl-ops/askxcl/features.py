"""Ask XCL fun features: /stats, /earn, /roast, /gm, /quiz and block milestones.

Data comes from the pool's Miningcore API (local on the pool server) and the
transparency page's stats.json. Only /roast uses Claude.
"""
import datetime, json, os, random, re, time, urllib.request

import askcore

POOL_API = os.environ.get('ASKXCL_POOL_API', 'http://127.0.0.1:4000/api/pools')
POOL_ID = 'xcl'
STATS_URL = 'https://community.projectxcl.com/data/stats.json'
HALVING = 2_102_400
BLOCKS_PER_DAY = 1440
REWARD = 50
BONUS_END = datetime.date(2027, 3, 15)
MILESTONE_EVERY = 5000
STATE_FILE = os.path.join(askcore.HERE, 'state.json')


def _get(url, timeout=10):
    req = urllib.request.Request(url, headers={'User-Agent': 'AskXCL/1.0'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode('utf-8'))


def fmt_hash(h):
    units = ['H/s', 'KH/s', 'MH/s', 'GH/s', 'TH/s', 'PH/s']
    i, v = 0, float(h or 0)
    while v >= 1000 and i < len(units) - 1:
        v /= 1000
        i += 1
    return f'{v:,.2f} {units[i]}'


def fmt_xcl(x):
    return f'{x:,.2f} XCL' if x < 1000 else f'{x:,.0f} XCL'


def pool():
    return _get(POOL_API + '/' + POOL_ID)['pool']


def height():
    return int(pool()['networkStats']['blockHeight'])


def bonus_active():
    return datetime.date.today() <= BONUS_END


# ---------- /stats ----------

def stats_text():
    p = pool()
    net, ps = p['networkStats'], p['poolStats']
    h = int(net['blockHeight'])
    lines = ['⛏ XCL network right now', '',
             f'Block height: {h:,}',
             f'Network hashrate: {fmt_hash(net["networkHashrate"])}',
             f'Difficulty: {net["networkDifficulty"]:.4f}',
             f'Pool: {fmt_hash(ps["poolHashrate"])} from {ps["connectedMiners"]} miner'
             f'{"" if ps["connectedMiners"] == 1 else "s"}, 0% fee']
    try:
        s = _get(STATS_URL)
        lines.append(f'Supply: {int(s["chain"]["supply"]):,} XCL of {int(s["chain"]["maxSupply"]):,}')
        lines.append(f'Bridge reserve: {s["bridge"]["xcl"]:,.0f} XCL backing {s["bridge"]["wxcl"]:,.0f} wXCL')
    except Exception:
        pass
    left = HALVING - h
    lines.append(f'First halving: block {HALVING:,}, {left:,} blocks away (about {left / BLOCKS_PER_DAY / 365:.1f} years)')
    nxt = (h // MILESTONE_EVERY + 1) * MILESTONE_EVERY
    lines.append(f'Next milestone: block {nxt:,}, in about {_dur((nxt - h) * 60)}')
    lines += ['', 'Live details: https://explorer.projectxcl.com']
    return '\n'.join(lines)


def _dur(sec):
    if sec < 3600:
        return f'{max(1, round(sec / 60))} minutes'
    if sec < 2 * 86400:
        return f'{sec / 3600:.0f} hours'
    return f'{sec / 86400:.0f} days'


# ---------- /earn ----------

UNITS = {'': 1e6, 'h': 1, 'k': 1e3, 'kh': 1e3, 'm': 1e6, 'mh': 1e6, 'g': 1e9, 'gh': 1e9, 't': 1e12, 'th': 1e12}


def parse_hashrate(arg):
    m = re.fullmatch(r'\s*([0-9]+(?:[.,][0-9]+)?)\s*([kmgt]?h?)\s*(?:/s|ps)?\s*', (arg or '').lower())
    if not m:
        return None, None
    v = float(m.group(1).replace(',', '.'))
    u = m.group(2)
    return v * UNITS[u], u == ''


def earn_text(arg):
    hps, assumed = parse_hashrate(arg)
    if not hps:
        return 'Tell me a hashrate, for example: /earn 50 MH/s, /earn 2 GH/s or /earn 500 kH/s'
    net = float(pool()['networkStats']['networkHashrate'])
    if net <= 0:
        return 'I couldn\'t read the network hashrate just now. Try again in a minute.'
    share = hps / (net + hps)
    day = share * BLOCKS_PER_DAY * REWARD
    lines = [f'⛏ With {fmt_hash(hps)} on the pool right now' + (' (I assumed MH/s)' if assumed else '') + ':', '',
             f'About {fmt_xcl(day)} per day',
             f'About {fmt_xcl(day * 7)} per week']
    if bonus_active():
        bonus = min(day * 7 * 0.5, 2000)
        lines.append(f'Plus the early-miner bonus: about {fmt_xcl(bonus)} per week, paid Mondays until March 15, 2027')
    lines += ['', f'That would be {share * 100:.1f}% of the network ({fmt_hash(net)} now). '
              'Estimates change every block as miners come and go. Not financial advice, just hash math.',
              'Start mining: https://projectxcl.com/?page_id=144']
    return '\n'.join(lines)


# ---------- /roast ----------

ADDR_RE = re.compile(r'^(xcl1[02-9ac-hj-np-z]{20,80}|X[1-9A-HJ-NP-Za-km-z]{25,34})$')

ROAST_SYSTEM = """You are Ask XCL, a cheerful miner who lives in the XCL mines. Write a playful, friendly roast of an XCL pool miner from their stats.
Rules: 2 to 4 short sentences, plain text, at most one emoji. Tease the hashrate or payouts with mining humor, like a friend at the pool. Never insult the person, their looks, intelligence, money or anything outside mining. No swearing. No talk of price, value, getting rich or investing. Always end with an encouraging line. Never repeat the full address."""


def roast_text(addr, user_key):
    addr = (addr or '').strip()
    if not ADDR_RE.match(addr):
        return 'Give me an XCL address to roast, for example: /roast xcl1q...'
    limit = askcore.check_limits(user_key)
    if limit:
        return limit
    p = pool()
    try:
        m = _get(f'{POOL_API}/{POOL_ID}/miners/{addr}')
    except Exception:
        m = None
    workers = ((m or {}).get('performance') or {}).get('workers') or {}
    hr = sum(float(w.get('hashrate') or 0) for w in workers.values())
    if not m or (not hr and not m.get('totalPaid')):
        facts = 'This address has never mined on the pool: zero hashrate, zero payouts.'
    else:
        poolhr = float(p['poolStats']['poolHashrate'] or 0) or 1
        facts = (f'Current hashrate: {fmt_hash(hr)} ({hr / poolhr * 100:.2f}% of the pool). '
                 f'Workers online: {len(workers)}. Paid today: {float(m.get("todayPaid") or 0):,.2f} XCL. '
                 f'Total paid by the pool: {float(m.get("totalPaid") or 0):,.2f} XCL. '
                 f'Network hashrate: {fmt_hash(p["networkStats"]["networkHashrate"])}.')
    try:
        r = askcore.client().messages.create(
            model=askcore.MODEL, max_tokens=1000, system=ROAST_SYSTEM,
            messages=[{'role': 'user', 'content': f'Roast this miner ({addr[:8]}...). Stats: {facts}'}])
        text = ''.join(b.text for b in r.content if getattr(b, 'type', '') == 'text').strip()
        return text.replace('**', '') or 'My pickaxe broke mid-roast. Try again in a minute ⛏'
    except Exception:
        return 'My pickaxe broke mid-roast. Try again in a minute ⛏'


# ---------- /gm ----------

GREETINGS = ['gm, miners! ⛏', 'gm! The hashes are flowing.', 'gm from the XCL mines!', 'gm! Another block, another day.',
             'Good morning, miners!', 'gm! Grab your coffee and your pickaxe.']


def gm_text():
    try:
        p = pool()
        net = p['networkStats']
        h = int(net['blockHeight'])
        facts = [
            f'The chain is at block {h:,}, and a new one lands about every minute.',
            f'The network is humming at {fmt_hash(net["networkHashrate"])} right now.',
            f'{(h // MILESTONE_EVERY + 1) * MILESTONE_EVERY - h:,} blocks to go until the next milestone, block {(h // MILESTONE_EVERY + 1) * MILESTONE_EVERY:,}.',
            f'{HALVING - h:,} blocks until the first halving. Plenty of 50 XCL blocks left to dig.',
            f'{p["poolStats"]["connectedMiners"]} miner(s) are on the 0% fee pool right now.',
            'Fun fact: Excelsior is Latin for "ever upward".',
            'Fun fact: XCL difficulty adjusts every single block.',
            'Fun fact: if a block ever takes 30 minutes, stall protection makes mining easier so the chain keeps moving.',
            'Fun fact: the faucet gives 2 free XCL a day at faucet.projectxcl.com.',
        ]
    except Exception:
        facts = ['Fun fact: Excelsior is Latin for "ever upward".']
    return random.choice(GREETINGS) + '\n' + random.choice(facts)


# ---------- /quiz ----------

QUIZ = [
    ('How often does a new XCL block arrive, on target?', ['Every 10 seconds', 'Every minute', 'Every 10 minutes', 'Every hour'], 1,
     'XCL targets 1-minute blocks.'),
    ('Which proof-of-work algorithm does XCL use?', ['SHA-256', 'Scrypt', 'Ethash', 'RandomX'], 1,
     'XCL is a scrypt coin, like Litecoin and Dogecoin.'),
    ('What is the XCL block reward before the first halving?', ['12.5 XCL', '25 XCL', '50 XCL', '100 XCL'], 2,
     'Each block pays 50 XCL until the first halving.'),
    ('About how many XCL will ever exist?', ['21 million', '84 million', '210.24 million', 'Unlimited'], 2,
     'Total supply approaches about 210.24 million XCL.'),
    ('How often does the XCL block reward halve?', ['Every 210,000 blocks', 'Every 840,000 blocks', 'Every 2,102,400 blocks', 'Never'], 2,
     'Every 2,102,400 blocks, about every 4 years at 1-minute blocks.'),
    ('What fee does the XCL mining pool charge?', ['0%', '1%', '2%', '5%'], 0,
     'The pool at pool.projectxcl.com charges no fee.'),
    ('How many confirmations before newly mined XCL can be spent?', ['6', '20', '100', '1,000'], 2,
     'Coinbase maturity is 100 blocks.'),
    ('How much free XCL does the faucet give per day?', ['0.5 XCL', '2 XCL', '10 XCL', '50 XCL'], 1,
     'faucet.projectxcl.com gives 2 XCL a day.'),
    ('How big is the early-miner bonus on pool payouts?', ['+10%', '+25%', '+50%', '+100%'], 2,
     '+50% of weekly pool payouts for 90 days, paid every Monday.'),
    ('What backs each wXCL?', ['Nothing', 'One XCL in the bridge reserve', 'One CHAOS', 'US dollars'], 1,
     'Every wXCL is backed 1:1 by XCL held in the bridge reserve, checked live.'),
    ('How often does XCL difficulty adjust?', ['Every block', 'Every 2,016 blocks', 'Once a day', 'Once a week'], 0,
     'Since block 15,000, LWMA adjusts difficulty every block.'),
    ('When does stall protection make mining easier?', ['After 5 minutes', 'After 30 minutes without a block', 'After 1 day', 'Never'], 1,
     'After 30 minutes without a block, difficulty halves, then halves again every 5 minutes.'),
    ('When did XCL mainnet launch?', ['January 3, 2009', 'October 7, 2011', 'April 8, 2025', 'December 15, 2026'], 2,
     'Mainnet launched on April 8, 2025. December 15, 2026 is the public launch.'),
    ('What do XCL bech32 addresses start with?', ['bc1', 'ltc1', 'xcl1', '0x'], 2,
     'Modern XCL addresses start with xcl1.'),
    ('Which pool port is for ASIC miners?', ['3333', '3334', '8080', '9888'], 1,
     'Port 3334 is for ASICs; 3333 is for CPUs and GPUs.'),
    ('Someone from "XCL support" DMs you first. What is it?', ['Real support', 'A giveaway', 'A scam', 'A bot test'], 2,
     'No one from XCL ever DMs first. Treat it as a scam.'),
    ('Who should you give your recovery phrase to?', ['XCL support', 'A moderator', 'The bridge', 'No one, ever'], 3,
     'Never share your recovery phrase or private keys with anyone.'),
    ('Where can you see every large XCL holder and the bridge reserve?', ['Nowhere', 'community.projectxcl.com', 'A private Discord', 'An exchange'], 1,
     'The transparency page at community.projectxcl.com shows it live.'),
    ('What does "Excelsior" mean?', ['Fast money', 'Ever upward', 'Hard work', 'Big block'], 1,
     'Excelsior is Latin for "ever upward".'),
    ('XCL Core is based on which software?', ['Bitcoin Core', 'Litecoin Core', 'Geth', 'Monero'], 1,
     'XCL Core is a fork of Litecoin Core 0.21.'),
    ('What payout method does the XCL pool use?', ['PPS', 'PPLNS', 'SOLO only', 'FPPS'], 1,
     'The pool pays with PPLNS, every 10 minutes from 1 XCL.'),
    ('How much XCL can the bridge mint as wXCL in 24 hours?', ['100', '2,000', '50,000', 'No limit'], 1,
     'The bridge mints at most 2,000 XCL of wXCL in any 24 hours.'),
    ('How many confirmations does a bridge deposit of up to 100 XCL need?', ['1', '10', '60', '1,440'], 1,
     '10 confirmations, about 10 minutes. Bigger deposits wait longer.'),
]


def quiz_question():
    q, opts, ans, why = random.choice(QUIZ)
    return q, opts, ans, why


# ---------- milestones ----------

def load_state():
    try:
        with open(STATE_FILE) as f:
            return json.load(f)
    except Exception:
        return {'announce_chats': [], 'last_milestone': None}


def save_state(st):
    with open(STATE_FILE, 'w') as f:
        json.dump(st, f)


def milestone_check():
    """Returns a message if a new milestone block was reached since the last check, else None."""
    st = load_state()
    h = height()
    m = (h // MILESTONE_EVERY) * MILESTONE_EVERY
    if st.get('last_milestone') is None:
        st['last_milestone'] = m
        save_state(st)
        return None
    if m <= st['last_milestone']:
        return None
    st['last_milestone'] = m
    save_state(st)
    left = HALVING - m
    big = m % 50_000 == 0
    return ('\U0001f389 ' if big else '⛏ ') + f'Block {m:,} just landed on the XCL chain!\n\n' + \
        f'Thank you to every miner keeping it moving. {left:,} blocks (about {left / BLOCKS_PER_DAY / 365:.1f} years) ' \
        f'until the first halving. Next milestone: block {m + MILESTONE_EVERY:,}.\n\nExcelsior!'
