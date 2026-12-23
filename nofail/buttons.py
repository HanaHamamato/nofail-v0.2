import inspect
import re

import discord

from .defer import defer_now, get_settings, reply, start_timer
from .errors import report

registry = {}
clients = []
running = set()


def make_regex(pattern):
    regex = "nf:"
    for index, part in enumerate(re.split(r"\{(\w+)\}", pattern)):
        regex += f"(?P<{part}>[^:]+)" if index % 2 else re.escape(part)
    return regex


def make_id(pattern, names, values):
    if set(values) != set(names):
        raise ValueError(f"{pattern} needs these: {', '.join(names) or 'nothing'}")
    if any(not value or ":" in value for value in values.values()):
        raise ValueError("button values can't be empty or have : in them")
    custom_id = "nf:" + pattern.format(**values)
    if len(custom_id) > 100:
        raise ValueError("button id is too long, discord allows 100 characters")
    return custom_id


async def run(item, interaction, func, numbers, once):
    if once:
        item.item.disabled = True
        await interaction.response.edit_message(view=item.view)
    else:
        start_timer(interaction, get_settings(interaction.client)["wait"], thinking=False)

    try:
        values = {k: int(v) if k in numbers else v for k, v in item.fields.items()}
        await func(interaction, **values)
    except Exception as error:
        if once:
            item.item.disabled = False
            await interaction.edit_original_response(view=item.view)
        await report(interaction, error, f"button {func.__name__}")
    else:
        await defer_now(interaction, thinking=False)


def button(pattern, label=None, style=discord.ButtonStyle.grey, emoji=None, owner=None, once=False):
    names = re.findall(r"\{(\w+)\}", pattern)
    regex = make_regex(pattern)
    if owner and owner not in names:
        raise ValueError(f"owner is {owner} but {pattern} doesn't have it")

    def decorator(func):
        shape = re.sub(r"\?P<\w+>", "", regex)
        full_name = f"{func.__module__}.{func.__qualname__}"
        if shape in registry and registry[shape][0] != full_name:
            raise ValueError(f"{pattern} looks the same as another button")

        params = inspect.signature(func).parameters
        numbers = {n for n in names if n in params and params[n].annotation in (int, "int")}
        text = label or func.__name__.replace("_", " ")

        class Button(discord.ui.DynamicItem[discord.ui.Button], template=regex):
            def __init__(self, fields, item=None):
                if item is None:
                    custom_id = make_id(pattern, names, fields)
                    item = discord.ui.Button(label=text, style=style, emoji=emoji, custom_id=custom_id)
                super().__init__(item)
                self.fields = fields

            @classmethod
            async def from_custom_id(cls, interaction, item, match):
                return cls(match.groupdict(), item)

            async def callback(self, interaction):
                if owner and self.fields[owner] != str(interaction.user.id):
                    await reply(interaction, "this isn't your button", ephemeral=True)
                    return

                user = None if once else interaction.user.id
                key = (interaction.message.id, self.custom_id, user)
                if key in running:
                    await interaction.response.defer()
                    return

                running.add(key)
                try:
                    await run(self, interaction, func, numbers, once)
                finally:
                    running.discard(key)

        registry[shape] = (full_name, Button)
        for client in clients:
            client.add_dynamic_items(Button)

        def make(**values):
            return Button({k: str(v) for k, v in values.items()})

        return make

    return decorator


def view(*buttons):
    result = discord.ui.View(timeout=None)
    for item in buttons:
        result.add_item(item)
    return result


def register(client):
    if client not in clients:
        clients.append(client)
    if registry:
        client.add_dynamic_items(*(item for _, item in registry.values()))
