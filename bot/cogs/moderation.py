from datetime import timedelta

import discord
from discord import app_commands
from discord.ext import commands


class Moderation(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @app_commands.command(name="clear", description="Delete recent messages")
    @app_commands.describe(amount="Numero di messaggi da eliminare (1-100)")
    @app_commands.checks.has_permissions(manage_messages=True)
    @app_commands.checks.bot_has_permissions(
        manage_messages=True,
        read_message_history=True,
    )
    async def clear(self, interaction: discord.Interaction, amount: app_commands.Range[int, 1, 100]) -> None:
        if interaction.channel is None or not isinstance(
            interaction.channel,
            (discord.TextChannel, discord.Thread),
        ):
            await interaction.response.send_message(
                "This command can only be used in a text channel.",
                ephemeral=True,
            )
            return

        await interaction.response.defer(ephemeral=True)
        deleted = await interaction.channel.purge(limit=amount)
        embed = discord.Embed(
            title="🧹 Pulizia completata",
            description=f"Eliminati **{len(deleted)}** messaggi.",
            color=discord.Color.green(),
        )
        embed.set_footer(text=f"Richiesta da {interaction.user.display_name} • CronosMC Moderation")
        await interaction.followup.send(
            embed=embed,
            ephemeral=True,
        )

    @app_commands.command(name="timeout", description="Temporarily timeout a member")
    @app_commands.describe(
        member="Membro a cui applicare il timeout",
        minutes="Durata in minuti (1-10080)",
        reason="Motivo del timeout",
    )
    @app_commands.checks.has_permissions(moderate_members=True)
    @app_commands.checks.bot_has_permissions(moderate_members=True)
    async def timeout(
        self,
        interaction: discord.Interaction,
        member: discord.Member,
        minutes: app_commands.Range[int, 1, 10080],
        reason: str = "No reason provided",
    ) -> None:
        guild = interaction.guild
        if guild is None:
            await interaction.response.send_message(
                "This command can only be used in a server.",
                ephemeral=True,
            )
            return

        if member.top_role >= interaction.user.top_role and interaction.user.id != guild.owner_id:
            await interaction.response.send_message(
                "You cannot timeout a member with an equal or higher role.",
                ephemeral=True,
            )
            return

        await member.timeout(timedelta(minutes=minutes), reason=reason)
        embed = discord.Embed(
            title="⏳ Timeout applicato",
            description=f"{member.mention} è stato messo in timeout.",
            color=discord.Color.orange(),
        )
        embed.add_field(name="Durata", value=f"**{minutes}** minuti", inline=True)
        embed.add_field(name="Motivo", value=reason, inline=True)
        embed.set_footer(text=f"Moderatore: {interaction.user.display_name}")
        await interaction.response.send_message(
            embed=embed,
            ephemeral=True,
        )


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Moderation(bot))
