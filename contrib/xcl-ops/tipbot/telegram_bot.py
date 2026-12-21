#!/usr/bin/env python3
"""XCL tip bot for Telegram. Token comes from TELEGRAM_TOKEN in /root/tipbot/secrets.env.

In groups: reply to someone's message with /tip 5, or /tip @username 5 (works once
that person has used the bot). In a private chat with the bot, /tip @username 5 tips
quietly. Either way the person tipped gets a direct message, if they have started the
bot (Telegram doesn't let bots message anyone who hasn't). Balance, deposit and
withdraw only work in a private chat with the bot.
"""
import asyncio, html, os
from telegram import Update
from telegram.error import TelegramError
from telegram.constants import ChatType
from telegram.ext import Application, CommandHandler, ContextTypes
import tipcore
from tipcore import TipError

PLATFORM = 'telegram'
EXP = 'https://explorer.projectxcl.com/tx/'
c = tipcore.db()


def acct_of(user):
    return tipcore.account(c, PLATFORM, user.id, user.username)


def sender_label(user):
    return '@' + user.username if user.username else user.first_name


async def notify(ctx, acct, text):
    """DM the tipped person. Returns False if they haven't started the bot."""
    uid = tipcore.uid_of(c, acct)
    try:
        await ctx.bot.send_message(chat_id=int(uid), text=text)
        return True
    except (TelegramError, ValueError, TypeError):
        return False


def private(update):
    return update.effective_chat.type == ChatType.PRIVATE


async def need_private(update):
    await update.effective_message.reply_text('For privacy, use this command in a direct message with me.')


async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    acct_of(update.effective_user)
    await update.effective_message.reply_text(tipcore.HELP)


async def balance(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not private(update):
        return await need_private(update)
    a = acct_of(update.effective_user)
    note = ('\n\n' + tipcore.SUNSET_NOTICE) if tipcore.WITHDRAW_ONLY else ''
    await update.effective_message.reply_text('Your balance: ' + tipcore.fmt(tipcore.balance(c, a)) + note)


async def deposit(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not private(update):
        return await need_private(update)
    try:
        addr = await asyncio.to_thread(tipcore.deposit_address, c, acct_of(update.effective_user))
    except TipError as e:
        return await update.effective_message.reply_text(str(e))
    await update.effective_message.reply_text(
        f'Send XCL to:\n{addr}\nIt shows up after {tipcore.DEPOSIT_CONFS} confirmations (a few minutes).\n\n{tipcore.DEPOSIT_NOTE}')


async def tip(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    msg = update.effective_message
    if tipcore.WITHDRAW_ONLY:
        return await msg.reply_text(tipcore.SUNSET_NOTICE)
    sender = update.effective_user
    args = ctx.args
    target = None
    if msg.reply_to_message and msg.reply_to_message.from_user and len(args) == 1:
        u = msg.reply_to_message.from_user
        if u.is_bot:
            return await msg.reply_text("Bots can't receive tips.")
        target, label, amount = acct_of(u), (u.mention_html()), args[0]
    elif len(args) == 2 and args[0].startswith('@'):
        target = tipcore.find_by_name(c, PLATFORM, args[0])
        label, amount = html.escape(args[0]), args[1]
        if not target:
            return await msg.reply_text(f'{args[0]} has not used the tip bot yet. Reply to one of their messages with /tip AMOUNT instead.')
    else:
        hint = '/tip @username 5' if private(update) else 'Reply to a message with /tip 5, or use /tip @username 5'
        return await msg.reply_text(f'{hint}.' if private(update) else f'{hint}. To tip privately, send /tip @username 5 to me in a direct message.')
    try:
        sats = await asyncio.to_thread(tipcore.tip, c, acct_of(sender), target, amount)
    except TipError as e:
        return await msg.reply_text(str(e))
    where = None if private(update) else update.effective_chat.title
    text = tipcore.tip_notice(sender_label(sender), sats, where, tipcore.balance(c, target))
    told = await notify(ctx, target, text)
    if private(update):
        note = '' if told else " They haven't started me yet, so I couldn't message them. They'll see it in /balance."
        await msg.reply_html(f'You privately tipped {label} <b>{tipcore.fmt(sats)}</b>.{html.escape(note)}')
    else:
        await msg.reply_html(f'{sender.mention_html()} tipped {label} <b>{tipcore.fmt(sats)}</b>')


async def withdraw(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not private(update):
        return await need_private(update)
    if len(ctx.args) != 2:
        return await update.effective_message.reply_text('Usage: /withdraw ADDRESS AMOUNT')
    try:
        sats, fee, txid = await asyncio.to_thread(tipcore.withdraw, c, acct_of(update.effective_user), ctx.args[0], ctx.args[1])
    except TipError as e:
        return await update.effective_message.reply_text(str(e))
    await update.effective_message.reply_text(f'Sent {tipcore.fmt(sats)} (fee {tipcore.fmt(fee)}).\n{EXP}{txid}')


app = Application.builder().token(os.environ['TELEGRAM_TOKEN']).build()
for name, fn in (('start', start), ('help', start), ('balance', balance), ('deposit', deposit), ('tip', tip), ('withdraw', withdraw)):
    app.add_handler(CommandHandler(name, fn))
print('telegram bot starting', flush=True)
app.run_polling()
