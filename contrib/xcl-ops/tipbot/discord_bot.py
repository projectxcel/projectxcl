#!/usr/bin/env python3
"""XCL tip bot for Discord. Token comes from DISCORD_TOKEN in /root/tipbot/secrets.env.

Slash commands only, so the bot needs no privileged intents. Invite it with the
`bot` and `applications.commands` scopes and the Send Messages permission.
Whoever is tipped gets a direct message, so private tips still reach them.
"""
import asyncio, os
import discord
from discord import app_commands
import tipcore
from tipcore import TipError

PLATFORM = 'discord'
EXP = 'https://explorer.projectxcl.com/tx/'
intents = discord.Intents.default()
client = discord.Client(intents=intents)
tree = app_commands.CommandTree(client)
c = tipcore.db()


def acct_of(user):
    return tipcore.account(c, PLATFORM, user.id, user.name)


async def run(fn, *a):
    return await asyncio.to_thread(fn, *a)


async def notify(user, text):
    """DM someone. Returns False if their DMs are closed."""
    try:
        await user.send(text)
        return True
    except (discord.Forbidden, discord.HTTPException):
        return False


@tree.command(description='Show your XCL tip balance')
async def balance(inter: discord.Interaction):
    a = acct_of(inter.user)
    note = ('\n\n' + tipcore.SUNSET_NOTICE) if tipcore.WITHDRAW_ONLY else ''
    await inter.response.send_message(f'Your balance: **{tipcore.fmt(tipcore.balance(c, a))}**' + note, ephemeral=True)


@tree.command(description='Get your XCL deposit address')
async def deposit(inter: discord.Interaction):
    a = acct_of(inter.user)
    try:
        addr = await run(tipcore.deposit_address, c, a)
    except TipError as e:
        return await inter.response.send_message(str(e), ephemeral=True)
    await inter.response.send_message(
        f'Send XCL to:\n`{addr}`\nIt shows up after {tipcore.DEPOSIT_CONFS} confirmations (a few minutes).\n\n{tipcore.DEPOSIT_NOTE}', ephemeral=True)


@tree.command(description='Tip XCL to someone')
@app_commands.describe(user='Who to tip', amount='Amount of XCL, e.g. 5 or 0.5',
                       private='Only you and the person you tip will know about it')
async def tip(inter: discord.Interaction, user: discord.User, amount: str, private: bool = False):
    if tipcore.WITHDRAW_ONLY:
        return await inter.response.send_message(tipcore.SUNSET_NOTICE, ephemeral=True)
    if user.bot:
        return await inter.response.send_message("Bots can't receive tips.", ephemeral=True)
    dst = acct_of(user)
    try:
        sats = await run(tipcore.tip, c, acct_of(inter.user), dst, amount)
    except TipError as e:
        return await inter.response.send_message(str(e), ephemeral=True)
    where = inter.guild.name if inter.guild else None
    text = tipcore.tip_notice(f'@{inter.user.name}', sats, where, tipcore.balance(c, dst))
    if private:
        await inter.response.defer(ephemeral=True)
        told = await notify(user, text)
        note = '' if told else " They have direct messages turned off, so they weren't notified. They'll see it in /balance."
        await inter.followup.send(f'You privately tipped {user.mention} **{tipcore.fmt(sats)}**.{note}', ephemeral=True)
    else:
        await inter.response.send_message(f'{inter.user.mention} tipped {user.mention} **{tipcore.fmt(sats)}**')
        await notify(user, text)


@tree.command(description='Withdraw XCL to an address')
@app_commands.describe(address='Your XCL address', amount='Amount of XCL')
async def withdraw(inter: discord.Interaction, address: str, amount: str):
    await inter.response.defer(ephemeral=True, thinking=True)
    try:
        sats, fee, txid = await run(tipcore.withdraw, c, acct_of(inter.user), address, amount)
    except TipError as e:
        return await inter.followup.send(str(e), ephemeral=True)
    await inter.followup.send(f'Sent **{tipcore.fmt(sats)}** (fee {tipcore.fmt(fee)}).\n{EXP}{txid}', ephemeral=True)


@tree.command(name='xclhelp', description='How the XCL tip bot works')
async def xclhelp(inter: discord.Interaction):
    await inter.response.send_message(tipcore.HELP, ephemeral=True)


@client.event
async def on_ready():
    await tree.sync()
    print('discord bot ready as', client.user, flush=True)


client.run(os.environ['DISCORD_TOKEN'])
