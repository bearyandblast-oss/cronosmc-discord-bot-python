import asyncio
import logging
import os

import discord
from discord.ext import commands
from dotenv import load_dotenv


class CronosMCBot(commands.Bot):
    def __init__(self) -> None:
        intents = discord.Intents.default()
        intents.members = True
        intents.message_content = True

        super().__init__(
            command_prefix=commands.when_mentioned,
            intents=intents,
            help_command=None,
        )

    async def setup_hook(self) -> None:
        await self.load_extension("bot.cogs.general")
        await self.load_extension("bot.cogs.moderation")

        guild_id = os.getenv("DISCORD_GUILD_ID")
        if guild_id:
            guild = discord.Object(id=int(guild_id))
            self.tree.copy_global_to(guild=guild)
            await self.tree.sync(guild=guild)
        else:
            await self.tree.sync()

    async def on_ready(self) -> None:
        status_text = os.getenv("BOT_STATUS", "CronosMC")
        await self.change_presence(
            activity=discord.Activity(
                type=discord.ActivityType.watching,
                name=status_text,
            )
        )
        logging.info("Logged in as %s (%s)", self.user, self.user.id)

    async def on_app_command_error(
        self,
        interaction: discord.Interaction,
        error: discord.app_commands.AppCommandError,
    ) -> None:
        if isinstance(error, discord.app_commands.MissingPermissions):
            message = "You do not have permission to use this command."
        elif isinstance(error, discord.app_commands.BotMissingPermissions):
            message = "I do not have the required permissions for this command."
        elif isinstance(error, discord.app_commands.CommandOnCooldown):
            message = f"Please wait {error.retry_after:.1f} seconds."
        else:
            logging.exception("Unhandled application command error", exc_info=error)
            message = "An unexpected error occurred."

        if interaction.response.is_done():
            await interaction.followup.send(message, ephemeral=True)
        else:
            await interaction.response.send_message(message, ephemeral=True)


async def main() -> None:
    load_dotenv()

    logging.basicConfig(
        level=os.getenv("LOG_LEVEL", "INFO").upper(),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    token = os.getenv("DISCORD_TOKEN")
    if not token:
        raise RuntimeError("DISCORD_TOKEN is not set")

    async with CronosMCBot() as bot:
        await bot.start(token)


if __name__ == "__main__":
    asyncio.run(main())
