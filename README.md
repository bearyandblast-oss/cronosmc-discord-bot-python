# CronosMC Discord Bot

A modern Discord bot built in Python for the CronosMC community.

## Features

- Slash commands with focused, user-friendly responses
- Modular cogs for community, moderation, server setup, and support tickets
- Automatic Survival/Lifesteal channel layout and private staff tickets
- Configurable guild-only command syncing
- Friendly bot status and rich embed responses
- Docker support and environment-based configuration

## Setup

1. Install Python 3.11 or newer.
2. Create a bot application in the Discord Developer Portal and invite it with the `bot` and `applications.commands` OAuth scopes.
3. Enable **Server Members Intent** and **Message Content Intent** if needed.
4. Install dependencies:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -e ".[dev]"
   ```
5. Copy `.env.example` to `.env` and add the bot token. Set `DISCORD_GUILD_ID` to your server ID so slash commands are available there immediately.
6. Start the bot:
   ```bash
   python -m bot
   ```

## Commands

- `/ping` - Check bot latency
- `/botinfo` - Show bot information
- `/serverinfo` - Show server information
- `/poll question:... option1:... option2:...` - Create a reaction poll
- `/clear amount:...` - Delete recent messages (Manage Messages)
- `/timeout member:... minutes:...` - Temporarily timeout a member (Moderate Members)
- `/setupserver` - Create the information, Survival, Lifesteal, and support categories (Manage Server)
- `/ticketpanel staff_role:...` - Create the ticket panel and private ticket category (Manage Server)

The bot provides slash commands (use `/ping`, `/clear`, and so on). Set `DISCORD_GUILD_ID` to sync them immediately to one server. If it is empty, the bot registers global commands, which can take up to an hour to appear.

Run `/setupserver` once to create the CronosMC layout. Then run `/ticketpanel` and select the existing Staff role. The bot needs **Manage Channels**, **Send Messages**, **Embed Links**, and **Read Message History**; ticket channels are private to the opener and selected Staff role. Re-running `/ticketpanel` updates the existing panel. Closing a ticket locks it but preserves its history.

## Docker

```bash
docker compose up --build -d
```
