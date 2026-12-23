from .buttons import button, register, view
from .confirm import confirm
from .defer import auto_defer, edit, reply
from .errors import handle_errors
from .freeze import watch

__all__ = ["button", "confirm", "edit", "protect", "reply", "view"]


def protect(bot, wait=2.0, message="something broke, try again", log_channel=None, freeze=1.0):
    tree = getattr(bot, "tree", bot)
    client = tree.client
    client.nofail_settings = {"wait": wait, "message": message, "log_channel": log_channel}

    auto_defer(tree, wait)
    handle_errors(tree)
    register(client)

    if freeze:
        watch(client, freeze)
