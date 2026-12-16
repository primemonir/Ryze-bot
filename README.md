# ⚡ Terix Ryze Telegram Bot

A Telegram automation bot for the Ryze (Banglalink) digital ecosystem - multi-user OTP login,
automatic daily coin claims, a coin store for data packs, and an admin control hub.

**Made by Terix** · https://t.me/terix_bd · https://t.me/internetfor_al

## Features

- **OTP login** with a Ryze number (multi-user, multi-SIM, keeps sessions alive)
- **Channel join gate** - users must join the required Telegram channels before using the bot
- **Automatic daily claims** at 12:05 BST (configurable) with a fleet report to the admin
- **Coin Store** - exchange coins for 100MB / 1GB / 2GB / 5GB data packs
- **Admin hub** - pause/resume, broadcast, SIM limit, auto-claim time, claim-all, telemetry, DB export
- SQLite storage (WAL) with optional cloud backup via a GitHub Gist

## Setup

1. Create a bot with [@BotFather](https://t.me/BotFather) and copy the token.
2. Configure the environment:

```bash
export BOT_TOKEN="123456:ABC..."
export ADMIN_ID="123456789"          # your Telegram numeric ID
export GAMIZE_API_KEY="..."          # key for the Gamize rewards API
export DATA_DIR="./data"             # optional, defaults to ./data
export PORT="10000"                  # optional, health server port
```

3. Install and run:

```bash
pip install -r requirements.txt
python3 bot.py
```

Docker: `docker build -t terix-ryze-bot . && docker run -e BOT_TOKEN=... terix-ryze-bot`

## Notes

- Make the bot an **administrator** of the required channels, otherwise membership checks fail.
- `/start` is the only command; everything else is menu buttons.
- Use responsibly and only with accounts you own or are authorized to manage.
