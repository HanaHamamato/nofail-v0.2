import asyncio
import unittest

from fakes import FakeInteraction
from nofail.defer import auto_defer, reply


class FakeTree:
    async def interaction_check(self, interaction):
        return True


class DeferTest(unittest.IsolatedAsyncioTestCase):
    async def run_command(self, seconds):
        tree = FakeTree()
        auto_defer(tree, 0.05)
        interaction = FakeInteraction()
        await tree.interaction_check(interaction)
        await asyncio.sleep(seconds)
        await reply(interaction, "done")
        return interaction

    async def test_fast_command(self):
        interaction = await self.run_command(0)
        self.assertEqual(interaction.response.type, "message")
        self.assertEqual(interaction.response.sent, ["done"])

    async def test_slow_command(self):
        interaction = await self.run_command(0.2)
        self.assertEqual(interaction.response.type, "deferred")
        self.assertEqual(interaction.followup.sent, ["done"])


if __name__ == "__main__":
    unittest.main()
