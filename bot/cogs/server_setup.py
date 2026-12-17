import discord
from discord import app_commands
from discord.ext import commands


SERVER_LAYOUT = {
    "📌・INFORMAZIONI": ("👋・benvenuto", "📜・regole", "📢・annunci"),
    "⚔️・SURVIVAL": ("💬・chat", "📖・guide", "🤖・comandi"),
    "🩸・LIFESTEAL": ("💬・chat", "📖・guide", "🤖・comandi"),
    "🎫・SUPPORTO": ("🎟️・apri-ticket",),
}


async def ensure_category(guild: discord.Guild, name: str) -> discord.CategoryChannel:
    category = discord.utils.get(guild.categories, name=name)
    if category is None:
        category = await guild.create_category(name, reason="CronosMC server setup")
    return category


async def ensure_text_channel(
    guild: discord.Guild,
    category: discord.CategoryChannel,
    name: str,
) -> discord.TextChannel:
    channel = discord.utils.get(category.text_channels, name=name)
    if channel is None:
        channel = await guild.create_text_channel(
            name,
            category=category,
            reason="CronosMC server setup",
        )
    return channel


class ServerSetup(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @app_commands.command(name="setupserver", description="Create the CronosMC server channel layout")
    @app_commands.guild_only()
    @app_commands.checks.has_permissions(manage_guild=True)
    @app_commands.checks.bot_has_permissions(manage_channels=True)
    async def setupserver(self, interaction: discord.Interaction) -> None:
        guild = interaction.guild
        if guild is None:
            await interaction.response.send_message(
                "This command can only be used in a server.",
                ephemeral=True,
            )
            return

        await interaction.response.defer(ephemeral=True, thinking=True)
        created_categories = 0
        created_channels = 0
        layout_lines = []

        for category_name, channel_names in SERVER_LAYOUT.items():
            existed = discord.utils.get(guild.categories, name=category_name) is not None
            category = await ensure_category(guild, category_name)
            created_categories += not existed
            channel_mentions = []

            for channel_name in channel_names:
                existed = discord.utils.get(category.text_channels, name=channel_name) is not None
                channel = await ensure_text_channel(guild, category, channel_name)
                created_channels += not existed
                channel_mentions.append(channel.mention)

            layout_lines.append(f"**{category.name}**\n{' • '.join(channel_mentions)}")

        embed = discord.Embed(
            title="✨ Struttura CronosMC pronta",
            description="\n\n".join(layout_lines),
            color=discord.Color.blurple(),
        )
        embed.set_footer(
            text=f"Create {created_categories} categorie e {created_channels} canali · "
            "nessun canale esistente è stato eliminato"
        )
        await interaction.followup.send(embed=embed, ephemeral=True)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(ServerSetup(bot))
