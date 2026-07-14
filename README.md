# Idle Clans Discord Bot

A Discord bot that tracks clan experience gains from [Idle Clans](https://idleclans.com/) and posts leaderboards and XP summaries to your server.

## Features

- **Skill Leaderboard** — Top 3 players per skill ranked by level
- **XP Gains Summary** — Clan-wide XP gains per skill with medals, level indicators, and level-up detection (⬆️)
- **Scheduled Posts** — Automatic weekly leaderboard and daily XP summaries
- **Per-Server Config** — Each Discord server can track a different clan with its own settings

---

## Prerequisites

- Python 3.10+
- A Discord bot token ([setup below](#discord-developer-portal-setup))

---

## Installation

```bash
git clone https://github.com/your-username/idle-clans-bot.git
cd idle-clans-bot
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
DISCORD_BOT_TOKEN=your_token_here
```

Run the bot:

```bash
python bot.py
```

---

## Discord Developer Portal Setup

1. Go to the [Discord Developer Portal](https://discord.com/developers/applications)
2. Click **New Application**, give it a name, and create it

### Bot Settings

3. Navigate to **Bot** in the left sidebar
4. Click **Reset Token** and copy it — this goes in your `.env` file
5. Under **Privileged Gateway Intents**, enable:
   - ✅ **Message Content Intent** (required for the bot to read message content)
6. Under **Authorization Flow**:
   - Uncheck **Public Bot** if you only want yourself to add it to servers

### OAuth2 — Inviting the Bot

7. Navigate to **OAuth2 → URL Generator**
8. Under **Scopes**, select:
   - ✅ `bot`
   - ✅ `applications.commands` (required for slash commands)
9. Under **Bot Permissions**, select:
   - ✅ Send Messages
   - ✅ Embed Links
   - ✅ Use Slash Commands
   - ✅ Read Message History (optional, for context)
10. Copy the generated URL and open it in your browser to invite the bot to your server

---

## Commands

| Command | Description |
|---|---|
| `/setclan <name>` | Set the clan to track (e.g. `NightBranch`) |
| `/sethours <hours>` | Set default lookback period in hours |
| `/setchannel <#channel>` | Set the channel for scheduled posts |
| `/setschedule <day> <hour> [minute]` | Set weekly leaderboard day/time (0=Mon, 6=Sun) |
| `/leaderboard [hours]` | Show top 3 players per skill by level |
| `/xpgains [hours]` | Show clan XP gains per skill with medals |

---

## Scheduled Posts

| Post | Frequency | Default Time |
|---|---|---|
| Skill Leaderboard (168h) | Weekly | Sunday at 20:00 server time |
| XP Gains Summary | Daily | Midnight server time |

Configure the weekly schedule with `/setschedule`. The daily post runs at midnight using the hours value from `/sethours`.

---

## File Structure

```
idle_clans_bot/
├── .env                # Bot token (never commit this)
├── .gitignore
├── requirements.txt
├── config.py           # XP table, constants, JSON helpers
├── bot.py              # Bot logic, commands, scheduled tasks
├── clan_config.json    # Auto-generated per-server settings
└── clan_history.json   # Auto-generated level history for ⬆️ detection
```

---

## API Reference

This bot uses the public Idle Clans API:

```
GET https://query.idleclans.com/api/Clan/{clanName}/experience?hours={hours}
```

No API key required. Returns clan-wide XP totals and per-player skill breakdowns.

---

## License

MIT