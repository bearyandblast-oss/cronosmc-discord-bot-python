# CronosMC Discord Bot

A modern Discord bot built in Python for the CronosMC community.

## Features

- Slash commands with focused, user-friendly responses
- Modular cogs for general and moderation features
- Configurable guild-only command syncing
- Friendly bot status and rich embed responses
- Docker support and environment-based configuration

## Setup

1. Install Python 3.11 or newer.
2. Create a bot application in the Discord Developer Portal.
3. Enable **Server Members Intent** and **Message Content Intent** if needed.
4. Install dependencies:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -e ".[dev]"
   ```
5. Copy `.env.example` to `.env` and add the bot token.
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

Set `DISCORD_GUILD_ID` for faster development syncs. Leave it empty to use global commands.

## Docker

```bash
docker compose up --build -d
```
