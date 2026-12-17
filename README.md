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

## Persistence on Railway (sessions survive redeploys)

Railway containers have an **ephemeral filesystem** — every redeploy wipes
local files, so user login sessions stored only on disk are lost. Use both:

1. **Railway Volume (primary):** service → Settings → Volumes → attach a
   volume with mount path `/data`. Set `DATA_DIR=/data`. Railway injects
   `RAILWAY_VOLUME_MOUNT_PATH` and the bot prefers it automatically.
2. **GitHub Gist cloud backup (safety net):** set `GITHUB_TOKEN` to a token
   with only the `gist` scope. On boot the bot finds its existing secret
   backup Gist (or creates one) and restores sessions from it; every login/
   settings change pushes a fresh snapshot. After the first boot, copy the
   printed `GIST_ID` into Railway variables to skip discovery.

Boot log line `[Storage] DATA_DIR=... volume=yes/no gist_backup=...` shows
which layers are active. If it prints `EPHEMERAL STORAGE`, sessions will
NOT survive the next redeploy.

The snapshot covers **all 8 database tables** (users, SIM accounts,
settings, whitelist, required channels, claim records, expired-session
alerts, cached spin rules) with row counts and a SHA-256 checksum. Backups
run on every change, periodically every `CLOUD_BACKUP_INTERVAL_SECONDS`
(default 900 = 15 min), and once more on shutdown. A failed backup logs
`[CloudDB] ❌ Backup FAILED (consecutive_failures=N)` with the last
successful backup time. On restore, the checksum is verified first and the
restored database must pass SQLite `integrity_check` plus per-table row
counts before anything is committed — a corrupt snapshot is rejected and
the local database is kept untouched.

> ⚠️ The Gist snapshot contains session tokens in plain text inside a
> *secret* Gist (anyone with the link can read it). Keep the token scoped
> to `gist` only, never share the Gist link, and prefer the Volume as the
> primary store.
