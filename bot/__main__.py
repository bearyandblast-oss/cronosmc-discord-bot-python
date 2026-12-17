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
        await self.load_extension("bot.cogs.server_setup")
        await self.load_extension("bot.cogs.tickets")

        guild_id = os.getenv("DISCORD_GUILD_ID")
        if guild_id:
            guild = discord.Object(id=int(guild_id))
            self.tree.copy_global_to(guild=guild)
            synced_commands = await self.tree.sync(guild=guild)
            logging.info(
                "Synced %d application commands to guild %s",
                len(synced_commands),
                guild_id,
            )
        else:
            synced_commands = await self.tree.sync()
            logging.info(
                "Synced %d global application commands",
                len(synced_commands),
            )
            logging.warning(
                "Global slash commands can take up to one hour to appear; "
                "set DISCORD_GUILD_ID for immediate guild sync."
            )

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
            message = "Non hai i permessi necessari per usare questo comando."
        elif isinstance(error, discord.app_commands.BotMissingPermissions):
            message = "Al bot manca un permesso necessario per completare il comando."
        elif isinstance(error, discord.app_commands.CommandOnCooldown):
            message = f"Aspetta ancora **{error.retry_after:.1f} secondi** prima di riprovare."
        else:
            logging.exception("Unhandled application command error", exc_info=error)
            message = "Si è verificato un errore imprevisto. Riprova più tardi."

        embed = discord.Embed(
            title="⚠️ Comando non completato",
            description=message,
            color=discord.Color.red(),
        )
        embed.set_footer(text="CronosMC • Se il problema continua, contatta lo staff.")

        if interaction.response.is_done():
            await interaction.followup.send(embed=embed, ephemeral=True)
        else:
            await interaction.response.send_message(embed=embed, ephemeral=True)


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
