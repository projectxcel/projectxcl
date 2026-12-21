#!/usr/bin/env python3
"""One-time sunset notice: DM every tip bot user who still has a balance.

Dry run by default (prints who would get a message). Send with --send.
Each account is messaged at most once (recorded in the sunset_dm table), so re-running is safe.
Tokens come from TELEGRAM_TOKEN / DISCORD_TOKEN (load /root/tipbot/secrets.env); they are never printed.
Telegram can only reach people who have started the bot; Discord only people whose DMs are open.
"""
import json, os, sqlite3, sys, time, urllib.error, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tipcore

PROJECT = {'projectxcldev', 'galacticreditsdev', 'quantumquirk69_60250'}  # the project's own accounts
MIN_SATS = int(tipcore.WITHDRAW_FEE * tipcore.COIN)                     # nothing to withdraw below the fee


def post(url, body, headers):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method='POST',
                                 headers={'Content-Type': 'application/json', 'User-Agent': 'XCLTipBot (sunset)', **headers})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read() or b'{}')


def send_telegram(uid, text):
    post('https://api.telegram.org/bot%s/sendMessage' % os.environ['TELEGRAM_TOKEN'], {'chat_id': int(uid), 'text': text}, {})


def send_discord(uid, text):
    h = {'Authorization': 'Bot ' + os.environ['DISCORD_TOKEN']}
    ch = post('https://discord.com/api/v10/users/@me/channels', {'recipient_id': str(uid)}, h)
    post('https://discord.com/api/v10/channels/%s/messages' % ch['id'], {'content': text}, h)


def main():
    send = '--send' in sys.argv
    c = sqlite3.connect(tipcore.DB, timeout=30)
    c.execute('CREATE TABLE IF NOT EXISTS sunset_dm(account INTEGER PRIMARY KEY, at INTEGER, ok INTEGER, note TEXT)')
    rows = c.execute('SELECT a.id, a.platform, a.uid, a.name, a.balance FROM accounts a '
                     'LEFT JOIN sunset_dm d ON d.account=a.id AND d.ok=1 '
                     'WHERE a.balance>? AND d.account IS NULL ORDER BY a.balance DESC', (MIN_SATS,)).fetchall()
    sent = failed = 0
    for acct, platform, uid, name, sats in rows:
        if (name or '').lower() in PROJECT:
            continue
        text = tipcore.SUNSET_DM % tipcore.fmt(sats)
        label = '%-8s %-24s %s' % (platform, name or '?', tipcore.fmt(sats))
        if not send:
            print('would send:', label)
            continue
        try:
            (send_telegram if platform == 'telegram' else send_discord)(uid, text)
            ok, note = 1, ''
            sent += 1
        except (urllib.error.HTTPError, urllib.error.URLError, KeyError, ValueError) as e:
            ok, note = 0, str(getattr(e, 'code', '') or e)[:80]
            failed += 1
        c.execute('INSERT OR REPLACE INTO sunset_dm VALUES (?,?,?,?)', (acct, int(time.time()), ok, note))
        c.commit()
        print('sent  ' if ok else 'FAILED', label, note)
        time.sleep(1)
    if not send:
        print('\n--- message ---\n' + tipcore.SUNSET_DM % '[BALANCE]' + '\n\nDry run only. Add --send to send.')
    else:
        print('done: %d sent, %d could not be reached' % (sent, failed))


if __name__ == '__main__':
    main()
