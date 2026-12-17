from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

import pytest


def test_package_metadata_exists():
    import pathlib

    assert pathlib.Path("pyproject.toml").is_file()


@pytest.mark.asyncio
async def test_clear_defers_before_purging_messages():
    from bot.cogs.moderation import Moderation

    events = []

    class TextChannel:
        async def purge(self, *, limit):
            events.append(("purge", limit))
            return [object(), object()]

    interaction = Mock()
    interaction.channel = TextChannel()
    interaction.response.defer = AsyncMock(side_effect=lambda **_: events.append(("defer",)))
    interaction.followup.send = AsyncMock()

    with patch("bot.cogs.moderation.discord.TextChannel", TextChannel):
        await Moderation.clear.callback(Moderation(Mock()), interaction, 10)

    assert events == [("defer",), ("purge", 10)]
    interaction.followup.send.assert_awaited_once()
    result_embed = interaction.followup.send.await_args.kwargs["embed"]
    assert result_embed.description == "Eliminati **2** messaggi."


@pytest.mark.asyncio
async def test_bot_loads_all_documented_slash_commands():
    from bot.__main__ import CronosMCBot

    bot = CronosMCBot()
    try:
        await bot.load_extension("bot.cogs.general")
        await bot.load_extension("bot.cogs.moderation")
        await bot.load_extension("bot.cogs.server_setup")
        await bot.load_extension("bot.cogs.tickets")
        assert {command.name for command in bot.tree.get_commands()} == {
            "ping",
            "botinfo",
            "serverinfo",
            "poll",
            "clear",
            "timeout",
            "setupserver",
            "ticketpanel",
        }
        assert {
            item.custom_id
            for view in bot.persistent_views
            for item in view.children
        } == {"cronosmc:ticket:open", "cronosmc:ticket:close"}
    finally:
        await bot.close()


@pytest.mark.asyncio
async def test_server_layout_helpers_reuse_existing_category_and_channel():
    from bot.cogs.server_setup import ensure_category, ensure_text_channel

    channel = SimpleNamespace(name="💬・chat")
    category = SimpleNamespace(name="⚔️・SURVIVAL", text_channels=[channel])
    guild = SimpleNamespace(
        categories=[category],
        create_category=AsyncMock(),
        create_text_channel=AsyncMock(),
    )

    assert await ensure_category(guild, category.name) is category
    assert await ensure_text_channel(guild, category, channel.name) is channel
    guild.create_category.assert_not_awaited()
    guild.create_text_channel.assert_not_awaited()
