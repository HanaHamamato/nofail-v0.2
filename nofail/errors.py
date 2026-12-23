import io
import logging
import secrets
import traceback

import discord
from discord import app_commands

from .defer import get_settings, reply

log = logging.getLogger("nofail")


def pick_message(error):
    if isinstance(error, app_commands.CommandOnCooldown):
        return f"slow down, try again in {error.retry_after:.0f}s"
    if isinstance(error, app_commands.BotMissingPermissions):
        return "i don't have permission to do that"
    if isinstance(error, app_commands.CheckFailure):
        return "you can't use this command"
    if isinstance(getattr(error, "original", error), discord.Forbidden):
        return "i don't have permission to do that"
    return None


async def send_to_log(client, channel_id, code, name, error):
    text = "".join(traceback.format_exception(type(error), error, error.__traceback__))
    file = discord.File(io.BytesIO(text.encode()), "error.txt")
    try:
        channel = client.get_partial_messageable(channel_id)
        await channel.send(f"{name} crashed, code `{code}`", file=file)
    except discord.HTTPException as problem:
        log.warning("could not send the crash to your log channel: %s", problem)


async def report(interaction, error, name):
    settings = get_settings(interaction.client)
    message = pick_message(error)
    code = None

    if not isinstance(error, app_commands.CheckFailure):
        code = secrets.token_hex(2)
        log.error("%s crashed (code %s)", name, code, exc_info=error)
    if message is None:
        message = f"{settings['message']} (code {code})"

    try:
        await reply(interaction, message, ephemeral=True)
    except (discord.HTTPException, discord.InteractionResponded):
        log.warning("could not tell the user about the error")

    if code and settings["log_channel"]:
        await send_to_log(interaction.client, settings["log_channel"], code, name, error)


def handle_errors(tree):
    async def on_error(interaction, error):
        command = interaction.command
        if command and command._has_any_error_handlers():
            return
        name = command.qualified_name if command else "unknown command"
        await report(interaction, error, name)

    tree.error(on_error)
