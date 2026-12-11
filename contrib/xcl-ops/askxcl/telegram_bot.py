#!/usr/bin/env python3
"""Ask XCL on Telegram (@xcl_ai_bot). Token: TELEGRAM_TOKEN in /root/askxcl/secrets.env.

Groups: /ask <question>, or reply to one of the bot's answers, or mention the bot.
Private chat: any message is a question.
Fun: /stats /earn /roast /gm /quiz. Group admins: /announcehere and /announceoff
turn milestone posts (every 5,000 blocks) on or off for that group.
"""
import asyncio, os
from telegram import BotCommand, Update
from telegram.constants import ChatAction, ChatType, PollType
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters
import askcore, features


def key(update):
    return 'tg:' + str(update.effective_user.id)


async def typing(update, ctx):
    try:
        await ctx.bot.send_chat_action(chat_id=update.effective_chat.id, action=ChatAction.TYPING)
    except Exception:
        pass


async def send(update, text):
    await update.effective_message.reply_text(text[:4000], disable_web_page_preview=True)


async def reply_answer(update: Update, ctx: ContextTypes.DEFAULT_TYPE, question: str):
    await typing(update, ctx)
    await send(update, await asyncio.to_thread(askcore.answer, question, key(update), 'Telegram'))


async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await send(update, askcore.HELP)


async def ask(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = ' '.join(ctx.args or []).strip()
    if not q and update.effective_message.reply_to_message:
        q = update.effective_message.reply_to_message.text or ''
    if not q:
        return await send(update, 'Add your question after /ask, for example: /ask How do I start mining?')
    await reply_answer(update, ctx, q)


async def run_feature(update, ctx, fn, *args):
    await typing(update, ctx)
    try:
        text = await asyncio.to_thread(fn, *args)
    except Exception:
        text = 'I couldn\'t reach the mine just now. Try again in a minute ⛏'
    await send(update, text)


async def stats(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await run_feature(update, ctx, features.stats_text)


async def earn(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await run_feature(update, ctx, features.earn_text, ' '.join(ctx.args or []))


async def roast(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await run_feature(update, ctx, features.roast_text, ' '.join(ctx.args or []), key(update))


async def gm(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await run_feature(update, ctx, features.gm_text)


async def quiz(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q, opts, ans, why = features.quiz_question()
    await ctx.bot.send_poll(chat_id=update.effective_chat.id, question=q, options=opts, type=PollType.QUIZ,
                            correct_option_id=ans, explanation=why, is_anonymous=False)


async def is_admin(update, ctx):
    if update.effective_chat.type == ChatType.PRIVATE:
        return False
    try:
        m = await ctx.bot.get_chat_member(update.effective_chat.id, update.effective_user.id)
        return m.status in ('administrator', 'creator')
    except Exception:
        return False


async def announcehere(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, ctx):
        return await send(update, 'Only group admins can turn on milestone posts, and only in a group.')
    st = features.load_state()
    cid = update.effective_chat.id
    if cid not in st['announce_chats']:
        st['announce_chats'].append(cid)
        features.save_state(st)
    await send(update, '⛏ Milestone posts are on for this group. I\'ll post here every 5,000 blocks.')


async def announceoff(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, ctx):
        return await send(update, 'Only group admins can change milestone posts.')
    st = features.load_state()
    st['announce_chats'] = [c for c in st['announce_chats'] if c != update.effective_chat.id]
    features.save_state(st)
    await send(update, 'Milestone posts are off for this group.')


async def milestone_loop(app):
    while True:
        try:
            msg = await asyncio.to_thread(features.milestone_check)
            if msg:
                for cid in features.load_state().get('announce_chats', []):
                    try:
                        await app.bot.send_message(chat_id=cid, text=msg, disable_web_page_preview=True)
                    except Exception:
                        pass
        except Exception:
            pass
        await asyncio.sleep(120)


async def text(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    msg = update.effective_message
    if not msg or not msg.text:
        return
    if update.effective_chat.type == ChatType.PRIVATE:
        return await reply_answer(update, ctx, msg.text)
    me = ctx.bot.username or ''
    mentioned = me and ('@' + me.lower()) in msg.text.lower()
    replied = msg.reply_to_message and msg.reply_to_message.from_user and msg.reply_to_message.from_user.id == ctx.bot.id
    if mentioned or replied:
        q = msg.text.replace('@' + me, '').replace('@' + me.lower(), '').strip()
        await reply_answer(update, ctx, q)


async def post_init(app):
    await app.bot.set_my_commands([
        BotCommand('ask', 'Ask a question about XCL'),
        BotCommand('stats', 'Live XCL network stats'),
        BotCommand('earn', 'Estimate daily XCL, e.g. /earn 50 MH/s'),
        BotCommand('roast', 'Playfully roast a miner, e.g. /roast xcl1q...'),
        BotCommand('quiz', 'XCL trivia'),
        BotCommand('gm', 'Good morning, miners'),
        BotCommand('help', 'How Ask XCL works'),
    ])
    try:
        await app.bot.set_my_short_description('Your friendly guide to the XCL ecosystem: mining, wallets and crypto basics. ⛏')
        await app.bot.set_my_description("I'm Ask XCL, your friendly guide to the XCL mines. Ask me about the XCL ecosystem, "
                                         "mining, wallets and crypto basics. My answers come from the official Project XCL guides. "
                                         "I never DM first and never ask for your recovery phrase or private keys.")
    except Exception:
        pass
    app.create_task(milestone_loop(app))


def main():
    app = Application.builder().token(os.environ['TELEGRAM_TOKEN']).post_init(post_init).build()
    app.add_handler(CommandHandler(['start', 'help'], start))
    app.add_handler(CommandHandler('ask', ask))
    app.add_handler(CommandHandler('stats', stats))
    app.add_handler(CommandHandler('earn', earn))
    app.add_handler(CommandHandler('roast', roast))
    app.add_handler(CommandHandler('gm', gm))
    app.add_handler(CommandHandler('quiz', quiz))
    app.add_handler(CommandHandler('announcehere', announcehere))
    app.add_handler(CommandHandler('announceoff', announceoff))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text))
    askcore.guides_text()
    app.run_polling(allowed_updates=['message', 'poll_answer'])


if __name__ == '__main__':
    main()
