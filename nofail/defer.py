import asyncio
import logging

import discord

log = logging.getLogger("nofail")
tasks = set()
defaults = {"wait": 2.0, "message": "something broke, try again", "log_channel": None}
updates = (
    discord.InteractionResponseType.deferred_message_update,
    discord.InteractionResponseType.message_update,
)


def get_settings(client):
    return getattr(client, "nofail_settings", defaults)


def get_lock(interaction):
    return interaction.extras.setdefault("nofail_lock", asyncio.Lock())


async def defer_now(interaction, thinking=True):
    async with get_lock(interaction):
        if interaction.response.is_done():
            return
        try:
            await interaction.response.defer(thinking=thinking)
        except (discord.HTTPException, discord.InteractionResponded) as error:
            log.warning("could not defer: %s", error)
            return
        if thinking:
            interaction.extras["nofail_deferred"] = True


async def defer_later(interaction, wait, thinking):
    await asyncio.sleep(wait)
    await defer_now(interaction, thinking)


def start_timer(interaction, wait, thinking=True):
    task = asyncio.create_task(defer_later(interaction, wait, thinking))
    tasks.add(task)
    task.add_done_callback(tasks.discard)
    return task


def auto_defer(tree, wait):
    old_check = tree.interaction_check

    async def check(interaction):
        task = None
        if interaction.type is discord.InteractionType.application_command:
            task = start_timer(interaction, wait)

        allowed = await old_check(interaction)
        if not allowed and task:
            task.cancel()
        return allowed

    tree.interaction_check = check


async def remove_thinking(interaction):
    first = await interaction.original_response()
    if first.flags.loading:
        await interaction.edit_original_response(content="ok")
        await interaction.delete_original_response()


async def reply(interaction, content=None, **options):
    delete_after = options.pop("delete_after", None)
    if content is not None:
        options["content"] = content

    async with get_lock(interaction):
        if not interaction.response.is_done():
            await interaction.response.send_message(delete_after=delete_after, **options)
            return None

        deferred = interaction.extras.pop("nofail_deferred", False)
        if deferred and options.get("ephemeral"):
            await remove_thinking(interaction)

        sent = await interaction.followup.send(wait=True, **options)

    if delete_after is not None:
        await sent.delete(delay=delete_after)
    return sent


async def edit(interaction, **options):
    async with get_lock(interaction):
        if not interaction.response.is_done():
            await interaction.response.edit_message(**options)
        elif interaction.response.type in updates:
            await interaction.edit_original_response(**options)
        else:
            await interaction.message.edit(**options)
