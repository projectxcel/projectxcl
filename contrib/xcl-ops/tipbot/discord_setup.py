#!/usr/bin/env python3
"""One-off (re-runnable) layout for the official XCL Discord server, done through the tip bot.

Usage: python3 discord_setup.py GUILD_ID
Needs DISCORD_TOKEN in the environment and the bot in the server with Manage Channels,
Manage Messages, View Channels, Send Messages, Embed Links and Read Message History.
Channels are matched by name, so running it again fixes the layout instead of duplicating it.
"""
import json, os, sys, time, urllib.request, urllib.error

API = 'https://discord.com/api/v10'
TOKEN = os.environ['DISCORD_TOKEN']
GUILD = sys.argv[1]
SEND, VIEW = 1 << 11, 1 << 10
CATEGORY, TEXT, VOICE = 4, 0, 2

WELCOME = """**Welcome to Project XCL**
XCL is a proof-of-work coin anyone can mine with an ordinary computer. No purchase needed.

**New here?** Start with the guide: https://projectxcl.com/?page_id=138
**Get free XCL:** https://faucet.projectxcl.com
**Mine on the pool (0% fee):** https://pool.projectxcl.com
**Tip people here:** use `/tip` in #tips. Set `private` to True for a quiet tip.

**Rules**
1. Be decent. No harassment, hate or spam.
2. No shilling other projects, referral links or paid promotion.
3. Price talk goes in #price-and-markets. Nothing here is financial advice.
4. English in the main channels, please.

**Stay safe**
- No one from XCL will DM you first. The only exception is the XCL Tip Bot telling you that someone tipped you, and those notices never have links or ask you to do anything.
- Need private help? Open a ticket in #open-a-ticket. Only staff can see it.
- No one will ever need your seed words, private keys or passwords. Anyone asking is a scammer.
- The real bot is **XCL Tip Bot** in this server and **@XCLTIPBOT** on Telegram."""

LINKS = """**Official links**
Website: https://projectxcl.com
Start here guide: https://projectxcl.com/?page_id=138
Mining pool: https://pool.projectxcl.com
Faucet: https://faucet.projectxcl.com
Transparency and community wallet: https://community.projectxcl.com
Pay with XCL: https://pay.projectxcl.com
Explorer: https://explorer.projectxcl.com
GitHub: https://github.com/projectxcel
Telegram group: https://t.me/projectxcl
Discord invite: https://discord.gg/yc9zTTuB73
Telegram dev: @Projectxcldev
X: https://x.com/ProjectXCL
Project history: https://projectxcel.com
Email: hello@projectxcl.ai

Anything not on this list is not official."""

# (category, [(channel, type, topic, read_only)])
LAYOUT = [
    ('START HERE', [
        ('welcome-and-rules', TEXT, 'Read this first.', True),
        ('announcements', TEXT, 'Official news and releases.', True),
        ('official-links', TEXT, 'The only official XCL links.', True),
    ]),
    ('COMMUNITY', [
        ('general', TEXT, 'Talk about anything XCL.', False),
        ('tips', TEXT, 'Use /tip here. Set private to True for a quiet tip.', False),
        ('price-and-markets', TEXT, 'Price talk lives here. Not financial advice.', False),
    ]),
    ('MINING', [
        ('mining-help', TEXT, 'Pool setup, cpuminer, GPUs and scrypt ASICs. Guide: https://pool.projectxcl.com', False),
        ('blocks-and-pool', TEXT, 'Pool stats and found blocks.', False),
    ]),
    ('BUILD', [
        ('chaossnail-and-bridge', TEXT, 'ChaosSnail L2, wXCL and the bridge.', False),
        ('bounties', TEXT, 'Earn XCL for useful work.', False),
        ('dev', TEXT, 'Code, bug reports and ideas. Issues: https://github.com/projectxcel/projectxcl/issues', False),
    ]),
    ('SUPPORT', [
        ('support', TEXT, 'Ask for help here. Never share your seed words or private keys.', False),
        ('open-a-ticket', TEXT, 'Need private help? Open a ticket with the button below. Only staff will see it.', True),
    ]),
    ('VOICE', [
        ('General', VOICE, None, False),
    ]),
]
# Staff roles, highest first. Permissions the bot can't grant (Administrator, kick, ban,
# timeout) are set by hand in Server Settings > Roles.
MANAGE_MSGS = 1 << 13
ROLES = [('Admin', 0xE74C3C, 0), ('Core Team', 0x9B59B6, MANAGE_MSGS), ('Moderator', 0x3498DB, MANAGE_MSGS),
         ('Trial Mod', 0x1ABC9C, MANAGE_MSGS)]
TICKET_TOOL = '557628352828014614'
STAFF_CATEGORY = '\U0001F3AB TICKETS'
RENAMES = {'crypto-mining': 'mining-help', 'Voice Channels': 'VOICE'}
REMOVE_IF_EMPTY = ['Text Channels']


def api(method, path, body=None):
    for _ in range(5):
        req = urllib.request.Request(API + path, method=method,
                                     data=json.dumps(body).encode() if body is not None else None,
                                     headers={'Authorization': 'Bot ' + TOKEN, 'Content-Type': 'application/json',
                                              'User-Agent': 'DiscordBot (https://projectxcl.com, 1.0)'})
        try:
            with urllib.request.urlopen(req) as r:
                data = r.read()
                return json.loads(data) if data else None
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(float(json.loads(e.read()).get('retry_after', 1)) + 0.2)
                continue
            raise SystemExit(f'{method} {path} -> {e.code} {e.read().decode()[:300]}')
    raise SystemExit('rate limited')


def main():
    me = api('GET', '/users/@me')
    chans = api('GET', f'/guilds/{GUILD}/channels')
    for c in chans:
        if c['name'] in RENAMES:
            c['name'] = RENAMES[c['name']]
            api('PATCH', f"/channels/{c['id']}", {'name': c['name']})
            print('renamed to', c['name'])
    by = lambda name, kind: next((c for c in chans if c['name'] == name and c['type'] == kind), None)
    ro = [{'id': GUILD, 'type': 0, 'deny': str(SEND), 'allow': '0'},
          {'id': me['id'], 'type': 1, 'allow': str(SEND | VIEW), 'deny': '0'}]
    roles = api('GET', f'/guilds/{GUILD}/roles')
    staff = []
    for name, color, perms in ROLES:
        r = next((x for x in roles if x['name'] == name), None)
        if not r:
            r = api('POST', f'/guilds/{GUILD}/roles', {'name': name, 'color': color, 'permissions': str(perms),
                                                     'hoist': True, 'mentionable': False})
            print('created role', name)
        staff.append(r['id'])
    hidden = [{'id': GUILD, 'type': 0, 'deny': str(VIEW), 'allow': '0'},
              {'id': me['id'], 'type': 1, 'allow': str(VIEW | SEND), 'deny': '0'},
              {'id': TICKET_TOOL, 'type': 1, 'allow': str(VIEW | SEND), 'deny': '0'}] + \
             [{'id': rid, 'type': 0, 'allow': str(VIEW | SEND), 'deny': '0'} for rid in staff]
    ids = {}
    for pos, (cat, items) in enumerate(LAYOUT):
        cc = by(cat, CATEGORY) or api('POST', f'/guilds/{GUILD}/channels', {'name': cat, 'type': CATEGORY})
        api('PATCH', f"/channels/{cc['id']}", {'position': pos})
        chans.append(cc)
        for i, (name, kind, topic, read_only) in enumerate(items):
            body = {'parent_id': cc['id'], 'position': i, 'permission_overwrites': ro if read_only else []}
            if topic:
                body['topic'] = topic
            ch = by(name, kind)
            if ch:
                ch = api('PATCH', f"/channels/{ch['id']}", body)
            else:
                ch = api('POST', f'/guilds/{GUILD}/channels', dict(body, name=name, type=kind))
                chans.append(ch)
            ids[name] = ch['id']
            print('ok', cat, '/', name)
    tc = by(STAFF_CATEGORY, CATEGORY) or api('POST', f'/guilds/{GUILD}/channels', {'name': STAFF_CATEGORY, 'type': CATEGORY})
    api('PATCH', f"/channels/{tc['id']}", {'position': len(LAYOUT), 'permission_overwrites': hidden})
    print('ok hidden category', STAFF_CATEGORY, '(staff only)')
    for name in REMOVE_IF_EMPTY:
        cat = by(name, CATEGORY)
        if cat and not any(c.get('parent_id') == cat['id'] for c in api('GET', f'/guilds/{GUILD}/channels')):
            api('DELETE', f"/channels/{cat['id']}")
            print('removed empty category', name)
    for name, text in (('welcome-and-rules', WELCOME), ('official-links', LINKS)):
        msgs = api('GET', f"/channels/{ids[name]}/messages?limit=20")
        mine = [m for m in msgs if m['author']['id'] == me['id']]
        if mine:
            api('PATCH', f"/channels/{ids[name]}/messages/{mine[-1]['id']}", {'content': text})
            print('updated post in', name)
        else:
            m = api('POST', f"/channels/{ids[name]}/messages", {'content': text, 'flags': 4})
            try:
                api('PUT', f"/channels/{ids[name]}/pins/{m['id']}")
                print('posted and pinned in', name)
            except SystemExit:
                print('posted in', name, '(not pinned: the bot lacks Pin Messages, which is fine in a read-only channel)')


main()
