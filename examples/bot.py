import asyncio
import os
import time

import discord
from discord.ext import commands

import nofail

bot = commands.Bot(command_prefix=commands.when_mentioned, intents=discord.Intents.default())
nofail.protect(bot, log_channel=int(os.environ.get("LOG_CHANNEL", 0)))


@nofail.button("wave:{user}", label="wave", owner="user")
async def wave(interaction, user: int):
    await nofail.reply(interaction, f"<@{user}> waves")


@nofail.button("claim:{coins}", label="claim", style=discord.ButtonStyle.green, once=True)
async def claim(interaction, coins: int):
    await nofail.reply(interaction, f"{interaction.user.mention} got {coins} coins")


@bot.tree.command()
async def fast(interaction: discord.Interaction):
    await nofail.reply(interaction, "hi")


@bot.tree.command()
async def slow(interaction: discord.Interaction):
    await asyncio.sleep(5)
    await nofail.reply(interaction, "done")


@bot.tree.command()
async def broken(interaction: discord.Interaction):
    print(1 / 0)


@bot.tree.command()
async def buttons(interaction: discord.Interaction):
    view = nofail.view(wave(user=interaction.user.id), claim(coins=50))
    await nofail.reply(interaction, "try these, then restart the bot and try again", view=view)


@bot.tree.command()
async def delete(interaction: discord.Interaction):
    if await nofail.confirm(interaction, "delete it?"):
        await nofail.reply(interaction, "deleted (not really)", ephemeral=True)
    else:
        await nofail.reply(interaction, "ok, keeping it", ephemeral=True)


@bot.tree.command()
async def freeze(interaction: discord.Interaction):
    time.sleep(2)
    await nofail.reply(interaction, "look at your console")


@bot.event
async def setup_hook():
    await bot.tree.sync()


bot.run(os.environ["TOKEN"])
