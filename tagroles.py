"""
tagroles.py — drop-in feature for the Discord bot.

Adds STACKABLE "tag" roles that are completely separate from the school roles.
Members can claim as many of these as they like, and remove them at any time.
The one-school-only rule in bot.py is untouched.

Commands:
  !roles              — list every available tag role and show which you have
  !role <name>        — claim a tag role (you can claim as many as you want)
  !removerole <name>  — remove a tag role you have

──────────────────────────────────────────────────────────────────────────────
TO INSTALL:

1. Put this file (tagroles.py) in the same folder as bot.py in your repo.

2. In bot.py, add ONE line to your existing setup_hook so it looks like this:

       @bot.event
       async def setup_hook():
           try:
               await bot.load_extension("suggestions")
           except Exception as e:
               print(f"⚠️ Could not load suggestions extension: {e}")
           try:
               await bot.load_extension("tagroles")
           except Exception as e:
               print(f"⚠️ Could not load tagroles extension: {e}")

3. Edit TAG_ROLES below to match the roles you actually want, and create those
   roles in your Discord server with the exact same names.
──────────────────────────────────────────────────────────────────────────────
"""

import discord
from discord.ext import commands

# ── Edit this list ─────────────────────────────────────────────────────────────
# Left side  = what people type after !role  (keep it lowercase, no spaces)
# Right side = the EXACT role name in your Discord server
#
# These are examples — replace them with whatever you actually want.
TAG_ROLES = {
    "minecraft":  "Minecraft",
    "events":     "Events",
    "announcements": "Announcements",
    "gaming":     "Gaming",
    "study":      "Study Group",
}
# ───────────────────────────────────────────────────────────────────────────────

TAG_ROLE_NAMES = set(TAG_ROLES.values())


class TagRoles(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    # ── Helpers ────────────────────────────────────────────────────────────────
    def resolve(self, name: str):
        """Turn user input into a real role name, or None if it isn't a tag role."""
        if not name:
            return None
        key = name.strip().lower().lstrip("@")
        # Match either the shorthand key or the full role name
        if key in TAG_ROLES:
            return TAG_ROLES[key]
        for role_name in TAG_ROLES.values():
            if role_name.lower() == key:
                return role_name
        return None

    def available_list(self) -> str:
        return "\n".join(f"• `!role {k}` → **{v}**" for k, v in TAG_ROLES.items())

    # ── !roles ─────────────────────────────────────────────────────────────────
    @commands.command(name="roles")
    async def list_roles(self, ctx):
        """Show every available tag role and which ones you already have."""
        have = [r.name for r in ctx.author.roles if r.name in TAG_ROLE_NAMES]

        embed = discord.Embed(
            title="Available roles",
            description=self.available_list(),
            color=discord.Color.blurple(),
        )
        embed.add_field(
            name="You currently have",
            value=", ".join(f"**{r}**" for r in have) if have else "_none yet_",
            inline=False,
        )
        embed.set_footer(text="You can claim as many of these as you like.")
        await ctx.reply(embed=embed, mention_author=True)

    # ── !role <name> ───────────────────────────────────────────────────────────
    @commands.command(name="role")
    async def add_tag_role(self, ctx, *, name: str = None):
        if not name:
            await ctx.reply(
                "⚠️ Tell me which role, e.g. `!role minecraft`\n"
                "Use `!roles` to see everything available.",
                mention_author=True,
            )
            return

        role_name = self.resolve(name)
        if role_name is None:
            await ctx.reply(
                f"❌ **{name}** isn't a claimable role. Use `!roles` to see the list.",
                mention_author=True,
            )
            return

        role = discord.utils.get(ctx.guild.roles, name=role_name)
        if role is None:
            await ctx.reply(
                f"⚠️ The role **{role_name}** doesn't exist on this server yet. "
                "Please ask an admin to create it.",
                mention_author=True,
            )
            return

        if role in ctx.author.roles:
            await ctx.reply(
                f"👍 You already have **{role_name}**. "
                f"Use `!removerole {name}` if you want to drop it.",
                mention_author=True,
            )
            return

        try:
            await ctx.author.add_roles(role, reason="Self-assigned tag role")
            await ctx.reply(f"✅ Added **{role_name}**!", mention_author=True)
        except discord.Forbidden:
            await ctx.reply(
                "⚠️ I don't have permission to assign that role. An admin needs to "
                "move my role above it in the server's role list.",
                mention_author=True,
            )
        except discord.HTTPException as e:
            await ctx.reply(f"⚠️ Something went wrong: {e}", mention_author=True)

    # ── !removerole <name> ─────────────────────────────────────────────────────
    @commands.command(name="removerole", aliases=["unrole"])
    async def remove_tag_role(self, ctx, *, name: str = None):
        if not name:
            await ctx.reply(
                "⚠️ Tell me which role to remove, e.g. `!removerole minecraft`",
                mention_author=True,
            )
            return

        role_name = self.resolve(name)
        if role_name is None:
            await ctx.reply(
                f"❌ **{name}** isn't a claimable role, so there's nothing to remove.",
                mention_author=True,
            )
            return

        role = discord.utils.get(ctx.guild.roles, name=role_name)
        if role is None or role not in ctx.author.roles:
            await ctx.reply(f"👍 You don't currently have **{role_name}**.", mention_author=True)
            return

        try:
            await ctx.author.remove_roles(role, reason="Self-removed tag role")
            await ctx.reply(f"✅ Removed **{role_name}**.", mention_author=True)
        except discord.Forbidden:
            await ctx.reply(
                "⚠️ I don't have permission to remove that role. An admin needs to "
                "move my role above it in the server's role list.",
                mention_author=True,
            )
        except discord.HTTPException as e:
            await ctx.reply(f"⚠️ Something went wrong: {e}", mention_author=True)


async def setup(bot: commands.Bot):
    await bot.add_cog(TagRoles(bot))
