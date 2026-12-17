import platform
import discord
from discord import app_commands
from discord.ext import commands


class General(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @app_commands.command(name="ping", description="Check the bot latency")
    async def ping(self, interaction: discord.Interaction) -> None:
        embed = discord.Embed(
            title="🏓 CronosMC • Pong!",
            description=f"Connessione attiva · **{round(self.bot.latency * 1000)} ms**",
            color=discord.Color.blurple(),
        )
        embed.set_footer(text="CronosMC Network")
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="botinfo", description="Show information about the bot")
    async def botinfo(self, interaction: discord.Interaction) -> None:
        embed = discord.Embed(
            title="✨ CronosMC • Il Bot",
            description="Il tuo punto di riferimento per la community CronosMC.",
            color=discord.Color.blurple(),
        )
        embed.add_field(name="🐍 Python", value=platform.python_version(), inline=True)
        embed.add_field(name="⚙️ discord.py", value=discord.__version__, inline=True)
        embed.add_field(name="🌐 Server", value=str(len(self.bot.guilds)), inline=True)
        embed.set_thumbnail(url=self.bot.user.display_avatar.url)
        embed.set_footer(text="Survival • Lifesteal • Community")
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="serverinfo", description="Show information about this server")
    async def serverinfo(self, interaction: discord.Interaction) -> None:
        guild = interaction.guild
        if guild is None:
            await interaction.response.send_message(
                "This command can only be used in a server.",
                ephemeral=True,
            )
            return

        embed = discord.Embed(
            title=f"🏰 {guild.name}",
            description=guild.description or "No server description.",
            color=discord.Color.green(),
        )
        embed.add_field(name="👥 Membri", value=str(guild.member_count), inline=True)
        embed.add_field(name="💬 Canali", value=str(len(guild.channels)), inline=True)
        embed.add_field(name="🎭 Ruoli", value=str(len(guild.roles)), inline=True)
        embed.add_field(
            name="👑 Owner",
            value=guild.owner.mention if guild.owner else "Non disponibile",
            inline=True,
        )
        embed.set_thumbnail(url=guild.icon.url if guild.icon else None)
        embed.set_footer(text="CronosMC Network")
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="poll", description="Create a quick two-option poll")
    @app_commands.describe(
        question="The poll question",
        option1="First poll option",
        option2="Second poll option",
    )
    async def poll(
        self,
        interaction: discord.Interaction,
        question: str,
        option1: str,
        option2: str,
    ) -> None:
        embed = discord.Embed(
            title="🗳️ Sondaggio CronosMC",
            description=f"### {question}",
            color=discord.Color.gold(),
        )
        embed.add_field(name="1️⃣ Prima scelta", value=option1, inline=False)
        embed.add_field(name="2️⃣ Seconda scelta", value=option2, inline=False)
        embed.set_footer(text=f"Sondaggio creato da {interaction.user.display_name} • Vota con una reazione")
        await interaction.response.send_message(embed=embed)
        message = await interaction.original_response()
        await message.add_reaction("\u0031\u20e3")
        await message.add_reaction("\u0032\u20e3")


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(General(bot))
