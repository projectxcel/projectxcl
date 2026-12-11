#!/usr/bin/env python3
"""Ask XCL on Discord. Token: DISCORD_TOKEN in /root/askxcl/secrets.env.

Slash commands only (/ask, /askhelp), so the bot needs no privileged intents.
Invite with scopes bot + applications.commands and permissions: Send Messages,
Embed Links, Read Message History.
"""
import asyncio, os
import discord
from discord import app_commands
import askcore

intents = discord.Intents.default()
client = discord.Client(intents=intents)
tree = app_commands.CommandTree(client)


@tree.command(description='Ask a question about XCL, mining, wallets or ChaosSnail')
@app_commands.describe(question='Your question, e.g. How do I start mining?')
async def ask(interaction: discord.Interaction, question: str):
    await interaction.response.defer(thinking=True)
    text = await asyncio.to_thread(askcore.answer, question, 'dc:' + str(interaction.user.id), 'Discord')
    body = f'**Q:** {discord.utils.escape_markdown(question[:300])}\n\n{text}'
    await interaction.followup.send(body[:1990], suppress_embeds=True,
                                    allowed_mentions=discord.AllowedMentions.none())


@tree.command(name='askhelp', description='How Ask XCL works')
async def askhelp(interaction: discord.Interaction):
    await interaction.response.send_message(askcore.HELP.replace('/ask followed by your question', '/ask'),
                                            ephemeral=True, suppress_embeds=True)


@client.event
async def on_ready():
    await tree.sync()
    print(f'Ask XCL ready as {client.user}', flush=True)


if __name__ == '__main__':
    askcore.guides_text()
    client.run(os.environ['DISCORD_TOKEN'])
