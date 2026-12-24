"""Commands-only channel. Set GUARD_CHANNEL_ID in Railway variables."""
import os

import discord
from discord.ext import commands

GUARD_CHANNEL_ID = int(os.getenv("GUARD_CHANNEL_ID", "0"))
NOTICE = "Create a profile using /profile create and follow the instructions to get access to the server"


class ChannelGuard(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        # Slash commands aren't typed messages, so they are never affected.
        if message.channel.id != GUARD_CHANNEL_ID or message.author.bot:
            return
        # Moderators can still talk in the channel
        if message.channel.permissions_for(message.author).manage_messages:
            return
        # Allow this bot's real ! commands
        ctx = await self.bot.get_context(message)
        if ctx.valid:
            return

        try:
            await message.delete()
        except discord.NotFound:
            pass  # already deleted
        except discord.Forbidden:
            print("⚠️ Bot needs the Manage Messages permission in the guarded channel.")
            return

        try:
            await message.author.send(NOTICE)
        except discord.Forbidden:
            # DMs closed: short-lived notice in the channel instead
            await message.channel.send(f"{message.author.mention} {NOTICE}", delete_after=10)


async def setup(bot: commands.Bot):
    await bot.add_cog(ChannelGuard(bot))
