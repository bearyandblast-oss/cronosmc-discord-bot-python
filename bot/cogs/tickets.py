import logging

import discord
from discord import app_commands
from discord.ext import commands

from bot.cogs.server_setup import ensure_category, ensure_text_channel


SUPPORT_CATEGORY = "🎫・SUPPORTO"
TICKETS_CATEGORY = "🎟️・TICKETS"
PANEL_CHANNEL = "🎟️・apri-ticket"
PANEL_TOPIC_PREFIX = "cronosmc-ticket-panel-staff-role:"
TICKET_TOPIC_PREFIX = "cronosmc-ticket-owner:"


class TicketPanelView(discord.ui.View):
    def __init__(self) -> None:
        super().__init__(timeout=None)

    @discord.ui.button(
        label="Apri un ticket",
        emoji="🎟️",
        style=discord.ButtonStyle.primary,
        custom_id="cronosmc:ticket:open",
    )
    async def open_ticket(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button[discord.ui.View],
    ) -> None:
        guild = interaction.guild
        panel_channel = interaction.channel
        if guild is None or not isinstance(panel_channel, discord.TextChannel):
            await interaction.response.send_message(
                "I ticket si possono aprire solo dal pannello del server.",
                ephemeral=True,
            )
            return

        topic = panel_channel.topic or ""
        if not topic.startswith(PANEL_TOPIC_PREFIX):
            await interaction.response.send_message(
                "Questo pannello non è configurato. Chiedi a un amministratore di rieseguire `/ticketpanel`.",
                ephemeral=True,
            )
            return

        try:
            staff_role_id = int(topic.removeprefix(PANEL_TOPIC_PREFIX))
        except ValueError:
            await interaction.response.send_message(
                "La configurazione del pannello non è valida. Riesegui `/ticketpanel`.",
                ephemeral=True,
            )
            return

        staff_role = guild.get_role(staff_role_id)
        if staff_role is None:
            await interaction.response.send_message(
                "Il ruolo Staff del pannello non esiste più. Riesegui `/ticketpanel` con un ruolo valido.",
                ephemeral=True,
            )
            return

        await interaction.response.defer(ephemeral=True, thinking=True)
        existing_ticket = next(
            (
                channel
                for channel in guild.text_channels
                if (channel.topic or "").startswith(
                    f"{TICKET_TOPIC_PREFIX}{interaction.user.id};"
                )
                and not channel.name.startswith("closed-")
            ),
            None,
        )
        if existing_ticket is not None:
            await interaction.followup.send(
                f"Hai già un ticket aperto: {existing_ticket.mention}",
                ephemeral=True,
            )
            return

        try:
            category = await ensure_category(guild, TICKETS_CATEGORY)
        except discord.Forbidden:
            await interaction.followup.send(
                "Non posso creare la categoria ticket: verifica che il bot abbia **Gestire canali**.",
                ephemeral=True,
            )
            return
        except discord.HTTPException:
            logging.exception("Discord rejected ticket category creation")
            await interaction.followup.send(
                "Discord non è riuscito a creare la categoria ticket. Riprova tra poco.",
                ephemeral=True,
            )
            return

        safe_name = "".join(
            char.lower() if char.isalnum() else "-"
            for char in interaction.user.display_name
        ).strip("-")
        channel_name = f"ticket-{safe_name[:70] or 'player'}-{str(interaction.user.id)[-4:]}"
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=False),
            interaction.user: discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True,
                read_message_history=True,
                attach_files=True,
                embed_links=True,
            ),
            staff_role: discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True,
                read_message_history=True,
                attach_files=True,
                embed_links=True,
            ),
        }
        if guild.me is not None:
            overwrites[guild.me] = discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True,
                read_message_history=True,
                manage_channels=True,
            )

        try:
            ticket_channel = await guild.create_text_channel(
                channel_name,
                category=category,
                topic=f"{TICKET_TOPIC_PREFIX}{interaction.user.id};staff-role:{staff_role.id}",
                overwrites=overwrites,
                reason=f"Ticket opened by {interaction.user}",
            )
        except discord.Forbidden:
            await interaction.followup.send(
                "Non posso creare il canale privato: verifica i permessi **Gestire canali** del bot.",
                ephemeral=True,
            )
            return
        except discord.HTTPException:
            logging.exception("Discord rejected ticket channel creation")
            await interaction.followup.send(
                "Discord non è riuscito a creare il ticket. Riprova tra poco.",
                ephemeral=True,
            )
            return

        embed = discord.Embed(
            title="🎟️ Ticket aperto",
            description=(
                f"Ciao {interaction.user.mention}! Descrivi qui il problema e il team "
                f"{staff_role.mention} ti risponderà appena possibile."
            ),
            color=discord.Color.blurple(),
        )
        embed.add_field(name="Prossimo passo", value="Spiega in dettaglio come possiamo aiutarti.")
        embed.set_footer(text="La cronologia viene conservata anche dopo la chiusura.")
        try:
            await ticket_channel.send(embed=embed, view=TicketCloseView())
        except discord.Forbidden:
            await interaction.followup.send(
                f"Il ticket è stato creato in {ticket_channel.mention}, ma il bot non può inviare il messaggio iniziale.",
                ephemeral=True,
            )
            return
        except discord.HTTPException:
            logging.exception("Discord rejected the initial ticket message")
            await interaction.followup.send(
                f"Il ticket è stato creato in {ticket_channel.mention}, ma il messaggio iniziale non è stato inviato.",
                ephemeral=True,
            )
            return
        await interaction.followup.send(
            f"Ticket creato: {ticket_channel.mention}",
            ephemeral=True,
        )


class TicketCloseView(discord.ui.View):
    def __init__(self) -> None:
        super().__init__(timeout=None)

    @discord.ui.button(
        label="Chiudi ticket",
        emoji="🔒",
        style=discord.ButtonStyle.secondary,
        custom_id="cronosmc:ticket:close",
    )
    async def close_ticket(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button[discord.ui.View],
    ) -> None:
        guild = interaction.guild
        channel = interaction.channel
        if guild is None or not isinstance(channel, discord.TextChannel):
            await interaction.response.send_message(
                "Questo pulsante funziona solo dentro un ticket.",
                ephemeral=True,
            )
            return

        topic = channel.topic or ""
        if not topic.startswith(TICKET_TOPIC_PREFIX):
            await interaction.response.send_message(
                "Questo canale non risulta essere un ticket.",
                ephemeral=True,
            )
            return

        metadata = topic.removeprefix(TICKET_TOPIC_PREFIX).split(";")
        try:
            owner_id = int(metadata[0])
            staff_role_id = int(metadata[1].removeprefix("staff-role:"))
        except (IndexError, ValueError):
            await interaction.response.send_message(
                "I dati del ticket non sono validi; chiedi aiuto a un amministratore.",
                ephemeral=True,
            )
            return

        member = interaction.user
        staff_role = guild.get_role(staff_role_id)
        is_staff = (
            isinstance(member, discord.Member)
            and (
                member.guild_permissions.manage_guild
                or (staff_role is not None and staff_role in member.roles)
            )
        )
        if member.id != owner_id and not is_staff:
            await interaction.response.send_message(
                "Solo chi ha aperto il ticket o il team Staff può chiuderlo.",
                ephemeral=True,
            )
            return

        await interaction.response.defer(ephemeral=True, thinking=True)
        owner = guild.get_member(owner_id)
        if owner is not None:
            await channel.set_permissions(
                owner,
                send_messages=False,
                reason=f"Ticket closed by {member}",
            )
        await channel.edit(
            name=f"closed-{channel.name.removeprefix('closed-')}"[:100],
            reason=f"Ticket closed by {member}",
        )
        if interaction.message is not None:
            await interaction.message.edit(view=None)
        await interaction.followup.send(
            "Ticket chiuso. Il canale resta visibile allo staff per conservare la cronologia.",
            ephemeral=True,
        )


class Tickets(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @app_commands.command(name="ticketpanel", description="Create the private support ticket panel")
    @app_commands.describe(staff_role="Role that can view and answer private tickets")
    @app_commands.guild_only()
    @app_commands.checks.has_permissions(manage_guild=True)
    @app_commands.checks.bot_has_permissions(
        manage_channels=True,
    )
    async def ticketpanel(
        self,
        interaction: discord.Interaction,
        staff_role: discord.Role,
    ) -> None:
        guild = interaction.guild
        if guild is None:
            await interaction.response.send_message(
                "Questo comando si usa solo in un server.",
                ephemeral=True,
            )
            return
        if staff_role.is_default():
            await interaction.response.send_message(
                "Scegli un ruolo Staff specifico, non @everyone.",
                ephemeral=True,
            )
            return

        await interaction.response.defer(ephemeral=True, thinking=True)
        support_category = await ensure_category(guild, SUPPORT_CATEGORY)
        panel_channel = await ensure_text_channel(guild, support_category, PANEL_CHANNEL)
        await ensure_category(guild, TICKETS_CATEGORY)
        if guild.me is None:
            await interaction.followup.send(
                "Non riesco a verificare i miei permessi nel server. Riprova dopo aver riavviato il bot.",
                ephemeral=True,
            )
            return

        panel_permissions = panel_channel.permissions_for(guild.me)
        required_permissions = {
            "visualizzare il canale": panel_permissions.view_channel,
            "inviare messaggi": panel_permissions.send_messages,
            "inviare embed": panel_permissions.embed_links,
            "leggere la cronologia": panel_permissions.read_message_history,
        }
        missing_permissions = [
            permission
            for permission, granted in required_permissions.items()
            if not granted
        ]
        if missing_permissions:
            await interaction.followup.send(
                "Nel canale del pannello mancano questi permessi al bot: "
                + ", ".join(missing_permissions)
                + ".",
                ephemeral=True,
            )
            return

        await panel_channel.edit(
            topic=f"{PANEL_TOPIC_PREFIX}{staff_role.id}",
            reason=f"Ticket panel configured by {interaction.user}",
        )

        embed = discord.Embed(
            title="🎫 Centro assistenza CronosMC",
            description=(
                "Ti serve una mano? Apri un ticket privato e il nostro team ti assisterà.\n\n"
                "🔒 **Privato:** lo vedrai solo tu e lo staff.\n"
                "🧭 **Chiaro:** descrivi il problema e aggiungi i dettagli utili.\n"
                "💬 **Diretto:** riceverai risposta qui, nel tuo ticket."
            ),
            color=discord.Color.blurple(),
        )
        embed.add_field(
            name="Prima di aprire",
            value="Controlla le guide e scegli un solo ticket per ogni richiesta.",
            inline=False,
        )
        embed.set_footer(text="CronosMC • Supporto Survival & Lifesteal")
        panel_message = None
        async for message in panel_channel.history(limit=100):
            if (
                self.bot.user is not None
                and message.author.id == self.bot.user.id
                and message.embeds
                and message.embeds[0].title == "🎫 Centro assistenza CronosMC"
            ):
                panel_message = message
                break

        if panel_message is None:
            await panel_channel.send(embed=embed, view=TicketPanelView())
        else:
            await panel_message.edit(embed=embed, view=TicketPanelView())
        await interaction.followup.send(
            f"Pannello pubblicato in {panel_channel.mention}. "
            f"I ticket saranno visibili a {staff_role.mention}.",
            ephemeral=True,
        )


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Tickets(bot))
    bot.add_view(TicketPanelView())
    bot.add_view(TicketCloseView())
