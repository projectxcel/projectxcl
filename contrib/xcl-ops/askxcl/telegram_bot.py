#!/usr/bin/env python3
"""Ask XCL on Telegram (@xcl_ai_bot). Token: TELEGRAM_TOKEN in /root/askxcl/secrets.env.

Groups: /ask <question>, or reply to one of the bot's answers, or mention @xcl_ai_bot.
Private chat: any message is a question.
"""
import asyncio, os
from telegram import BotCommand, Update
from telegram.constants import ChatAction, ChatType
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters
import askcore


def key(update):
    return 'tg:' + str(update.effective_user.id)


async def reply_answer(update: Update, ctx: ContextTypes.DEFAULT_TYPE, question: str):
    msg = update.effective_message
    try:
        await ctx.bot.send_chat_action(chat_id=update.effective_chat.id, action=ChatAction.TYPING)
    except Exception:
        pass
    text = await asyncio.to_thread(askcore.answer, question, key(update), 'Telegram')
    await msg.reply_text(text[:4000], disable_web_page_preview=True)


async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text(askcore.HELP, disable_web_page_preview=True)


async def ask(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = ' '.join(ctx.args or []).strip()
    if not q and update.effective_message.reply_to_message:
        q = update.effective_message.reply_to_message.text or ''
    if not q:
        return await update.effective_message.reply_text('Add your question after /ask, for example: /ask How do I start mining?')
    await reply_answer(update, ctx, q)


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
    await app.bot.set_my_commands([BotCommand('ask', 'Ask a question about XCL'),
                                   BotCommand('help', 'How Ask XCL works')])
    try:
        await app.bot.set_my_short_description('Your friendly guide to the XCL ecosystem: mining, wallets and crypto basics. \u26cf')
        await app.bot.set_my_description("I'm Ask XCL, your friendly guide to the XCL mines. Ask me about the XCL ecosystem, "
                                         "mining, wallets and crypto basics. My answers come from the official Project XCL guides. "
                                         "I never DM first and never ask for your recovery phrase or private keys.")
    except Exception:
        pass


def main():
    app = Application.builder().token(os.environ['TELEGRAM_TOKEN']).post_init(post_init).build()
    app.add_handler(CommandHandler(['start', 'help'], start))
    app.add_handler(CommandHandler('ask', ask))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text))
    askcore.guides_text()
    app.run_polling(allowed_updates=['message'])


if __name__ == '__main__':
    main()
