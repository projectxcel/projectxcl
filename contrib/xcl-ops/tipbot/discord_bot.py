#!/usr/bin/env python3
"""XCL tip bot for Discord. Token comes from DISCORD_TOKEN in /root/tipbot/secrets.env."""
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


@tree.command(description='Show your XCL tip balance')
async def balance(inter: discord.Interaction):
    a = acct_of(inter.user)
    await inter.response.send_message(f'Your balance: **{tipcore.fmt(tipcore.balance(c, a))}**', ephemeral=True)


@tree.command(description='Get your XCL deposit address')
async def deposit(inter: discord.Interaction):
    a = acct_of(inter.user)
    addr = await run(tipcore.deposit_address, c, a)
    await inter.response.send_message(
        f'Send XCL to:\n`{addr}`\nIt shows up after {tipcore.DEPOSIT_CONFS} confirmations (a few minutes).\n\n{tipcore.DEPOSIT_NOTE}', ephemeral=True)


@tree.command(description='Tip XCL to someone')
@app_commands.describe(user='Who to tip', amount='Amount of XCL, e.g. 5 or 0.5')
async def tip(inter: discord.Interaction, user: discord.User, amount: str):
    if user.bot:
        return await inter.response.send_message("Bots can't receive tips.", ephemeral=True)
    try:
        sats = await run(tipcore.tip, c, acct_of(inter.user), acct_of(user), amount)
    except TipError as e:
        return await inter.response.send_message(str(e), ephemeral=True)
    await inter.response.send_message(f'{inter.user.mention} tipped {user.mention} **{tipcore.fmt(sats)}**')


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
