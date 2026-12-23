# nofail

stops your discord.py commands and buttons from just failing

discord only waits 3 seconds for a reply. if you're slow, nofail tells discord to wait. if you crash, the user gets a short message and you get the error.

## new in 0.2

this is the upgraded version of [nofail 0.1](https://github.com/HanaHamamato/nofail-v0.1). i added a lot:

- buttons that still work after you restart your bot
- buttons only the right person can click
- spam clicking doesn't run a button twice at the same time
- tells you which line is freezing your bot
- crash codes, and a log channel for the full error
- yes/no questions in one line

## install

```
pip install git+https://github.com/HanaHamamato/nofail-v0.2
```

already have 0.1? use `pip install --upgrade` with the same link.

## start

```python
import nofail

nofail.protect(bot)
```

then use `nofail.reply(interaction, ...)` instead of `interaction.response.send_message(...)`

## buttons

```python
@nofail.button("close:{user}", label="close", owner="user")
async def close(interaction, user: int):
    await nofail.reply(interaction, "closed")

@bot.tree.command()
async def ticket(interaction):
    view = nofail.view(close(user=interaction.user.id))
    await nofail.reply(interaction, "your ticket", view=view)
```

- the stuff in `{}` gets saved inside the button, so it survives restarts
- `owner="user"` means only that user can click it
- `once=True` turns the button off after one use. if it crashes it turns back on
- use `nofail.edit(interaction, ...)` to change the message the button is on

## yes or no

```python
if await nofail.confirm(interaction, "delete it?"):
    await nofail.reply(interaction, "gone")
```

## settings

```python
nofail.protect(bot, wait=1.5, message="oops", log_channel=123456789, freeze=2)
```

- `wait` is how long before it tells discord to hang on
- `log_channel` is a channel id for crash reports. keep that channel private, errors can have secret stuff in them
- `freeze` is how many seconds stuck counts as frozen. `None` turns it off

## good to know

- only buttons made with `nofail.button` survive restarts. old buttons stay dead
- a yes/no question that's still waiting won't survive a restart
- `once` buttons can't open popup forms
- if a button's message is private, do `nofail.edit` before `nofail.reply`
- the freeze detector only tells you about it, it can't unfreeze anything
- crash messages don't cover hybrid commands
- if you have your own `bot.tree.on_error`, set it after `protect`
- popup forms (modals) need to open right away

## try the example

put your bot token in an environment variable called `TOKEN` (and a channel id in `LOG_CHANNEL` if you want crash reports), then:

```
pip install .
python examples/bot.py
```

## tests

```
python -m unittest discover tests
```

## license

MIT
