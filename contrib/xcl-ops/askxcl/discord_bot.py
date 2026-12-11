#!/usr/bin/env python3
"""Ask XCL on Discord. Token: DISCORD_TOKEN in /root/askxcl/secrets.env.

Slash commands only, so the bot needs no privileged intents:
  /ask /stats /earn /roast /quiz /gm /askhelp
Invite with scopes bot + applications.commands and permissions: Send Messages,
Embed Links, Read Message History, Use Application Commands.
"""
import asyncio, os
import discord
from discord import app_commands
import askcore, features

intents = discord.Intents.default()
client = discord.Client(intents=intents)
tree = app_commands.CommandTree(client)
NONE = discord.AllowedMentions.none()


def key(interaction):
    return 'dc:' + str(interaction.user.id)


async def run(interaction, fn, *args, prefix=''):
    await interaction.response.defer(thinking=True)
    try:
        text = await asyncio.to_thread(fn, *args)
    except Exception:
        text = 'I couldn\'t reach the mine just now. Try again in a minute ⛏'
    await interaction.followup.send((prefix + text)[:1990], suppress_embeds=True, allowed_mentions=NONE)


@tree.command(description='Ask a question about XCL, mining or wallets')
@app_commands.describe(question='Your question, e.g. How do I start mining?')
async def ask(interaction: discord.Interaction, question: str):
    await run(interaction, askcore.answer, question, key(interaction), 'Discord',
              prefix=f'**Q:** {discord.utils.escape_markdown(question[:300])}\n\n')


@tree.command(description='Live XCL network stats')
async def stats(interaction: discord.Interaction):
    await run(interaction, features.stats_text)


@tree.command(description='Estimate how much XCL a hashrate would mine')
@app_commands.describe(hashrate='For example 50 MH/s, 2 GH/s or 500 kH/s')
async def earn(interaction: discord.Interaction, hashrate: str):
    await run(interaction, features.earn_text, hashrate)


@tree.command(description="A friendly roast of a miner's pool stats")
@app_commands.describe(address='An XCL address (xcl1... or X...)')
async def roast(interaction: discord.Interaction, address: str):
    await run(interaction, features.roast_text, address, key(interaction))


@tree.command(description='Good morning, miners')
async def gm(interaction: discord.Interaction):
    await run(interaction, features.gm_text)


class QuizView(discord.ui.View):
    def __init__(self, options, answer, why):
        super().__init__(timeout=300)
        self.answer, self.why, self.answered = answer, why, set()
        for i, opt in enumerate(options):
            b = discord.ui.Button(label=opt[:80], style=discord.ButtonStyle.secondary, custom_id=f'q{i}')
            b.callback = self.make_cb(i)
            self.add_item(b)

    def make_cb(self, i):
        async def cb(interaction: discord.Interaction):
            if interaction.user.id in self.answered:
                return await interaction.response.send_message('You already answered this one ⛏', ephemeral=True)
            self.answered.add(interaction.user.id)
            if i == self.answer:
                msg = f'✅ Correct! {self.why}'
            else:
                msg = f'❌ Not quite. {self.why}'
            await interaction.response.send_message(msg, ephemeral=True)
        return cb


@tree.command(description='XCL trivia')
async def quiz(interaction: discord.Interaction):
    q, opts, ans, why = features.quiz_question()
    await interaction.response.send_message(f'⛏ **XCL quiz:** {q}', view=QuizView(opts, ans, why),
                                            allowed_mentions=NONE)


@tree.command(name='askhelp', description='How Ask XCL works')
async def askhelp(interaction: discord.Interaction):
    await interaction.response.send_message(askcore.HELP.replace('/earn 50 MH/s', '/earn hashrate:50 MH/s')
                                            .replace('/roast xcl1q...', '/roast address:xcl1q...'),
                                            ephemeral=True, suppress_embeds=True)


@client.event
async def on_ready():
    await tree.sync()
    print(f'Ask XCL ready as {client.user}', flush=True)


if __name__ == '__main__':
    askcore.guides_text()
    client.run(os.environ['DISCORD_TOKEN'])
