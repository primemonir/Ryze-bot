#!/usr/bin/env python3
"""
=============================================================================
  👑 BRAND: PRIME RYZE BOT | OWNER: PRIME MONIR
  📢 CHANNEL: https://t.me/primemonir22
=============================================================================
  PRIME RYZE BOT - NEXT-GEN AUTOMATION ENGINE (5B CUSTOM LIMIT)
  Features:
    ✦ High-End Animated UI & Progress Loader
    ✦ OTP Login & Multi-SIM Session Manager
    ✦ Live Balance, Data, Voice & Coin Telemetry
    ✦ Custom Daily Coin Claim Engine (1.5M up to 5 Billion)
    ✦ Coin Store (100MB / 1GB / 2GB / 5GB) & 24/7 Auto-Claim
    ✦ Prime Admin Command Center & Cloud Sync
=============================================================================
"""

import os
import io
import time
import json
import uuid
import re
import sqlite3
import hashlib
import threading
from datetime import datetime, timezone, timedelta
import requests
from flask import Flask, request
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, BotCommand, BotCommandScopeChat, BotCommandScopeDefault

# Bangladesh Standard Time (UTC+6)
BST = timezone(timedelta(hours=6))

GAMIZE_API_KEY = os.environ.get("GAMIZE_API_KEY", "JpNaECzAU8kM454GEyVd").strip()

# Custom Claim Limits (Users capped by Admin setting; Admin unrestricted up to 100B)
MIN_CUSTOM_CLAIM = 1_500_000
DEFAULT_USER_MAX_CLAIM = 5_000_000_000
MAX_USER_CLAIM_CAP = 5_000_000_000
MAX_ADMIN_CLAIM = 100_000_000_000

def format_coin_short(amount):
    try:
        val = int(amount or 0)
    except Exception:
        val = 0
    if val >= 1_000_000_000:
        s = f"{val / 1_000_000_000:.2f}".rstrip("0").rstrip(".")
        return f"{s}B"
    if val >= 1_000_000:
        s = f"{val / 1_000_000:.2f}".rstrip("0").rstrip(".")
        return f"{s}M"
    if val >= 1_000:
        s = f"{val / 1_000:.1f}".rstrip("0").rstrip(".")
        return f"{s}K"
    return str(val)

def parse_coin_amount(raw_text):
    if not raw_text:
        return None
    s = str(raw_text).strip().upper().replace(",", "").replace("_", "").replace(" ", "")
    m = re.match(r"^(\d+(?:\.\d+)?)([KMB])?$", s)
    if not m:
        return None
    num = float(m.group(1))
    suffix = m.group(2)
    mult = 1
    if suffix == "K":
        mult = 1_000
    elif suffix == "M":
        mult = 1_000_000
    elif suffix == "B":
        mult = 1_000_000_000
    return int(round(num * mult))

# ================= CONFIGURATION =================
BOT_TOKEN = os.environ.get("BOT_TOKEN", "").strip()
ADMIN_ID = int(os.environ.get("ADMIN_ID", "0") or 0)
ADMIN_IDS = {ADMIN_ID} if ADMIN_ID else set()

def is_admin(user_id):
    return user_id in ADMIN_IDS

PORT = int(os.environ.get("PORT", 10000))
RENDER_EXTERNAL_URL = os.environ.get("RENDER_EXTERNAL_URL", "")

# Cloud Database Store via GitHub Gist (Optional; Fly.io uses persistent /data volume)
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "").strip()
GIST_ID = os.environ.get("GIST_ID", "").strip()

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML", threaded=False)

# ================= PRIME ULTRA UI & ANIMATION ENGINE v4.0 =================
BRAND_HEADER = "╭━〔 💠 <b>𝐏𝐑𝐈𝐌𝐄 𝐑𝐘𝐙𝐄 𝐁𝐎𝐓</b> 💠 〕━╮"
BRAND_DIVIDER = "╰━━━━━━━━━━━━━━━━━━━━━━╯"
BRAND_CHANNEL_URL = "https://t.me/primemonir22"

def get_brand_name():
    try:
        return get_setting("bot_brand_name", "𝐏𝐑𝐈𝐌𝐄 𝐑𝐘𝐙𝐄 𝐁𝐎𝐓")
    except Exception:
        return "𝐏𝐑𝐈𝐌𝐄 𝐑𝐘𝐙𝐄 𝐁𝐎𝐓"

def get_brand_header():
    return f"╭━〔 💠 <b>{get_brand_name()}</b> 💠 〕━╮"

def get_welcome_tagline():
    try:
        return get_setting("welcome_tagline", "Next-Gen Ryze Automation • 5B Engine • 24/7 Cloud Sync")
    except Exception:
        return "Next-Gen Ryze Automation • 5B Engine • 24/7 Cloud Sync"

def get_support_url():
    try:
        return get_setting("support_url", BRAND_CHANNEL_URL)
    except Exception:
        return BRAND_CHANNEL_URL

def is_channel_gate_enabled():
    try:
        return get_setting("channel_gate_enabled", "1") == "1"
    except Exception:
        return True

def play_loading_animation(chat_id, title, steps, message_id=None, delay=0.30):
    """Renders a sleek multi-frame cyber progress loader with spinner in Telegram."""
    spinners = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧"]
    msg_id = message_id
    total = max(1, len(steps))
    for idx, step_text in enumerate(steps):
        pct = int(((idx + 1) / total) * 100)
        filled = max(1, int(round((pct / 100.0) * 12)))
        bar = "█" * filled + "░" * (12 - filled)
        sp = spinners[idx % len(spinners)]
        frame = (
            f"{get_brand_header()}\n"
            f"┃ ⟡ <b>{title}</b>\n"
            f"{BRAND_DIVIDER}\n"
            f"<blockquote>"
            f"{sp} <i>{step_text}</i>\n\n"
            f"<code>▕{bar}▏ {pct}%</code>"
            f"</blockquote>"
        )
        try:
            if msg_id is None:
                sent = bot.send_message(chat_id, frame)
                msg_id = sent.message_id
            else:
                bot.edit_message_text(frame, chat_id, msg_id)
        except Exception:
            if msg_id is None:
                sent = bot.send_message(chat_id, frame)
                msg_id = sent.message_id
        if idx < total - 1:
            time.sleep(delay)
    return msg_id
app = Flask(__name__)
active_main_menus = {}
active_main_menus_lock = threading.Lock()

# Bot commands registered cleanly at startup

# ================= FLASK & KEEP-ALIVE (FOR RENDER) =================
@app.route("/")
def health_check():
    now_str = datetime.now(BST).strftime("%Y-%m-%d %I:%M:%S %p BST")
    return (
        f"<div style='font-family:sans-serif;background:#0d1117;color:#e6edf3;padding:30px;border-radius:12px;max-width:480px;margin:40px auto;border:1px solid #30363d;'>"
        f"<h2 style='color:#58a6ff;margin-top:0;'>💎 PRIME RYZE BOT</h2>"
        f"<p><b>Status:</b> <span style='color:#3fb950;'>● ONLINE 24/7</span></p>"
        f"<p><b>BST Time:</b> {now_str}</p>"
        f"<p><b>Channel:</b> <a href='https://t.me/primemonir22' style='color:#58a6ff;'>@primemonir22</a></p>"
        f"</div>"
    ), 200

@app.route("/health")
def health():
    return "OK", 200

def run_flask():
    app.run(host="0.0.0.0", port=PORT)

def keep_alive_worker():
    """Keeps Render Free Tier instances awake by pinging every 8 minutes"""
    time.sleep(30)
    while True:
        target_url = RENDER_EXTERNAL_URL
        if not target_url and os.environ.get("RENDER_EXTERNAL_HOSTNAME"):
            target_url = f"https://{os.environ['RENDER_EXTERNAL_HOSTNAME']}"

        if target_url:
            try:
                r = requests.get(target_url, timeout=12)
                print(f"[Keep-Alive] Pinged {target_url} - Status: {r.status_code}")
            except Exception as e:
                print(f"[Keep-Alive] Ping failed: {e}")
        else:
            try:
                requests.get(f"http://127.0.0.1:{PORT}/", timeout=5)
            except Exception:
                pass
        time.sleep(480)

# ================= DATABASE (MULTI-USER SESSIONS) =================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# Persistence resolution (Railway deploys wipe the container filesystem):
# 1) RAILWAY_VOLUME_MOUNT_PATH - injected by Railway when a Volume is attached
#    to the service; this is the only local path that survives a redeploy.
# 2) DATA_DIR env (set it to the volume mount path, e.g. /data).
# 3) /data if present, else the app dir (both EPHEMERAL without a volume -
#    sessions then survive only via the GitHub Gist cloud sync below).
RAILWAY_VOLUME_MOUNT_PATH = os.environ.get("RAILWAY_VOLUME_MOUNT_PATH", "").strip()
DATA_DIR = (
    RAILWAY_VOLUME_MOUNT_PATH
    or os.environ.get("DATA_DIR", "").strip()
    or ("/data" if os.path.isdir("/data") else BASE_DIR)
)
os.makedirs(DATA_DIR, exist_ok=True)
ON_PERSISTENT_VOLUME = bool(RAILWAY_VOLUME_MOUNT_PATH) and os.path.abspath(DATA_DIR) == os.path.abspath(RAILWAY_VOLUME_MOUNT_PATH)
DB_FILE = os.path.join(DATA_DIR, "ryze_users.db")
BACKUP_FILE = os.path.join(DATA_DIR, "users_backup.json")

db_lock = threading.RLock()

def checkpoint_db():
    try:
        with db_lock:
            conn = get_db()
            conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
            conn.close()
    except Exception:
        pass

def _atomic_write_text(path, text):
    """Write via temp file + os.replace so a crash mid-write can never
    leave a half-written (corrupt) backup behind."""
    tmp_path = f"{path}.tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp_path, path)

def _load_backup_file():
    if os.path.exists(BACKUP_FILE):
        try:
            with open(BACKUP_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                return data
        except Exception:
            pass
    return {}

def load_backup_users():
    # BACKUP_FILE holds either the legacy flat {user_id: user} map or a
    # full cloud snapshot {"users": {...}, ...}; accept both.
    data = _load_backup_file()
    users = data.get("users")
    if isinstance(users, dict):
        return users
    return data

def save_backup_user(user_id, u_data):
    try:
        with db_lock:
            data = _load_backup_file()
            if isinstance(data.get("users"), dict):
                data["users"][str(user_id)] = u_data
            else:
                data[str(user_id)] = u_data
            _atomic_write_text(BACKUP_FILE, json.dumps(data, indent=2, ensure_ascii=False))
    except Exception:
        pass

def init_db():
    conn = sqlite3.connect(DB_FILE, timeout=15)
    try:
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA synchronous=NORMAL")
    except Exception:
        pass
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            msisdn TEXT,
            otp_token TEXT,
            access_token TEXT,
            refresh_token TEXT,
            expires_at INTEGER,
            device_id TEXT,
            state TEXT,
            auto_claim INTEGER DEFAULT 1,
            last_auto_claim TEXT,
            claim_times TEXT DEFAULT '00:00,12:00',
            streak_days INTEGER DEFAULT 0,
            total_claimed INTEGER DEFAULT 0,
            last_claim_date TEXT,
            first_name TEXT,
            username TEXT,
            last_claim_coins INTEGER DEFAULT 0,
            current_coins INTEGER DEFAULT 0,
            login_date TEXT,
            session_status TEXT DEFAULT 'logged_out',
            custom_claim_amount INTEGER DEFAULT 1500000
        )
    """)
    conn.commit()
    for col_sql in [
        "ALTER TABLE users ADD COLUMN auto_claim INTEGER DEFAULT 1",
        "ALTER TABLE users ADD COLUMN last_auto_claim TEXT",
        "ALTER TABLE users ADD COLUMN claim_times TEXT DEFAULT '00:00,12:00'",
        "ALTER TABLE users ADD COLUMN streak_days INTEGER DEFAULT 0",
        "ALTER TABLE users ADD COLUMN total_claimed INTEGER DEFAULT 0",
        "ALTER TABLE users ADD COLUMN last_claim_date TEXT",
        "ALTER TABLE users ADD COLUMN first_name TEXT",
        "ALTER TABLE users ADD COLUMN username TEXT",
        "ALTER TABLE users ADD COLUMN last_claim_coins INTEGER DEFAULT 0",
        "ALTER TABLE users ADD COLUMN current_coins INTEGER DEFAULT 0",
        "ALTER TABLE users ADD COLUMN login_date TEXT",
        "ALTER TABLE users ADD COLUMN session_status TEXT DEFAULT 'logged_out'",
        "ALTER TABLE users ADD COLUMN custom_claim_amount INTEGER DEFAULT 1500000"
    ]:
        try:
            c.execute(col_sql)
        except Exception:
            pass
    conn.commit()

    # Enterprise Admin & Access Control Tables
    c.execute("""
        CREATE TABLE IF NOT EXISTS bot_settings (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS access_whitelist (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            username TEXT,
            added_by INTEGER,
            added_at TEXT
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS required_channels (
            chat_id TEXT PRIMARY KEY,
            title TEXT,
            added_at TEXT
        )
    """)
    conn.commit()

    # Multi-SIM Support Table
    c.execute("""
        CREATE TABLE IF NOT EXISTS sim_accounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            msisdn TEXT UNIQUE,
            otp_token TEXT,
            access_token TEXT,
            refresh_token TEXT,
            expires_at INTEGER,
            device_id TEXT,
            is_active INTEGER DEFAULT 1,
            created_at TEXT,
            current_coins INTEGER DEFAULT 0,
            total_claimed INTEGER DEFAULT 0,
            streak_days INTEGER DEFAULT 0,
            last_claim_date TEXT,
            last_claim_coins INTEGER DEFAULT 0,
            last_auto_claim TEXT,
            session_status TEXT DEFAULT 'active'
        )
    """)
    for col_sql in [
        "ALTER TABLE sim_accounts ADD COLUMN current_coins INTEGER DEFAULT 0",
        "ALTER TABLE sim_accounts ADD COLUMN total_claimed INTEGER DEFAULT 0",
        "ALTER TABLE sim_accounts ADD COLUMN streak_days INTEGER DEFAULT 0",
        "ALTER TABLE sim_accounts ADD COLUMN last_claim_date TEXT",
        "ALTER TABLE sim_accounts ADD COLUMN last_claim_coins INTEGER DEFAULT 0",
        "ALTER TABLE sim_accounts ADD COLUMN last_auto_claim TEXT",
        "ALTER TABLE sim_accounts ADD COLUMN session_status TEXT DEFAULT 'active'"
    ]:
        try:
            c.execute(col_sql)
        except Exception:
            pass
    c.execute("""
        CREATE TABLE IF NOT EXISTS expired_session_alerts (
            user_id INTEGER,
            msisdn TEXT,
            PRIMARY KEY (user_id, msisdn)
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS daily_claim_records (
            msisdn TEXT PRIMARY KEY,
            claim_date TEXT NOT NULL,
            claimed_at TEXT,
            coins_gained INTEGER DEFAULT 0,
            last_balance INTEGER DEFAULT 0
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS cached_spin_rules (
            msisdn TEXT,
            rule_name TEXT,
            template_id TEXT,
            rule_id TEXT,
            offer_id TEXT,
            org_id TEXT,
            type_code INTEGER DEFAULT 2,
            reward_type INTEGER DEFAULT 3,
            quad_res INTEGER DEFAULT 6,
            last_session_id TEXT,
            last_activity_id TEXT,
            updated_at TEXT,
            PRIMARY KEY (msisdn, rule_name)
        )
    """)
    conn.commit()

    defaults = {
        "bot_access_mode": "public",
        "auto_claim_time": "12:05",
        "admin_alerts_enabled": "1",
        "max_sim_limit": "4",
        "max_custom_claim_limit": str(DEFAULT_USER_MAX_CLAIM),
        "daily_lock_enabled": "0",
        "rewardwon_replay_count": "1",
        "channel_gate_enabled": "1",
        "bot_brand_name": "𝐏𝐑𝐈𝐌𝐄 𝐑𝐘𝐙𝐄 𝐁𝐎𝐓",
        "welcome_tagline": "Next-Gen Ryze Automation • 5B Engine • 24/7 Cloud Sync",
        "support_url": "https://t.me/primemonir22",
        "pause_custom_message": "⏸️ <b>PRIME RYZE BOT — Maintenance Mode</b>\n\nThe bot is currently undergoing scheduled maintenance.\nOnly authorized & whitelisted accounts can use the service right now."
    }
    for k, v in defaults.items():
        c.execute("SELECT key FROM bot_settings WHERE key = ?", (k,))
        if not c.fetchone():
            c.execute("INSERT INTO bot_settings (key, value) VALUES (?, ?)", (k, v))
    conn.commit()

    # Seed ONLY Prime Monir official channel & clean any legacy channels
    c.execute("DELETE FROM required_channels WHERE chat_id IN ('@terix_bd', '@internetfor_al')")
    c.execute("INSERT OR IGNORE INTO required_channels (chat_id, title, added_at) VALUES (?, ?, ?)",
              ("@primemonir22", "PRIME MONIR Official", datetime.now(BST).strftime("%Y-%m-%d %H:%M:%S")))
    c.execute("INSERT OR REPLACE INTO bot_settings (key, value) VALUES ('channels_seeded', '1')")
    conn.commit()

    # Backfill session_status on existing users
    try:
        c.execute("""
            UPDATE users SET session_status = CASE
                WHEN access_token IS NOT NULL THEN 'active'
                WHEN session_status IS NULL OR session_status = '' THEN 'logged_out'
                ELSE session_status
            END
        """)
        c.execute("""
            UPDATE sim_accounts SET session_status = CASE
                WHEN access_token IS NOT NULL AND (session_status IS NULL OR session_status = '') THEN 'active'
                WHEN access_token IS NULL AND (session_status IS NULL OR session_status = '' OR session_status = 'active') THEN 'logged_out'
                ELSE session_status
            END
        """)
        conn.commit()
    except Exception:
        pass

    # Migrate any existing users into sim_accounts if not already tracked
    try:
        c.execute("""
            SELECT user_id, msisdn, otp_token, access_token, refresh_token, expires_at,
                   device_id, login_date, current_coins, total_claimed, streak_days,
                   last_claim_date, last_claim_coins, last_auto_claim
            FROM users WHERE msisdn IS NOT NULL AND access_token IS NOT NULL
        """)
        for u_row in c.fetchall():
            (u_uid, u_msisdn, u_otok, u_atok, u_rtok, u_exp, u_dev, u_logd,
             u_coins, u_tot, u_strk, u_ldate, u_lcoins, u_lauto) = u_row
            c.execute("SELECT id FROM sim_accounts WHERE msisdn = ?", (u_msisdn,))
            if not c.fetchone():
                c.execute("""
                    INSERT INTO sim_accounts (
                        user_id, msisdn, otp_token, access_token, refresh_token, expires_at,
                        device_id, is_active, created_at, current_coins, total_claimed,
                        streak_days, last_claim_date, last_claim_coins, last_auto_claim, session_status
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, 1, ?, ?, ?, ?, ?, ?, ?, 'active')
                """, (
                    u_uid, u_msisdn, u_otok, u_atok, u_rtok, u_exp, u_dev,
                    u_logd or "Auto-Migrated", u_coins or 0, u_tot or 0,
                    u_strk or 0, u_ldate, u_lcoins or 0, u_lauto
                ))
        conn.commit()
    except Exception:
        pass
    
    # Restore from backup JSON if DB is fresh
    c.execute("SELECT COUNT(*) FROM users")
    count = c.fetchone()[0]
    if count == 0:
        backups = load_backup_users()
        for uid_str, u in backups.items():
            try:
                sess_stat = u.get("session_status") or ("active" if u.get("access_token") else "logged_out")
                c.execute("""
                    INSERT OR REPLACE INTO users (
                        user_id, msisdn, otp_token, access_token, refresh_token, expires_at,
                        device_id, state, auto_claim, last_auto_claim, claim_times,
                        streak_days, total_claimed, last_claim_date,
                        first_name, username, last_claim_coins, current_coins, login_date, session_status, custom_claim_amount
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    int(u["user_id"]), u.get("msisdn"), u.get("otp_token"), u.get("access_token"),
                    u.get("refresh_token"), u.get("expires_at"), u.get("device_id"), u.get("state"),
                    u.get("auto_claim", 1), u.get("last_auto_claim"), u.get("claim_times", "00:00,12:00"),
                    u.get("streak_days", 0), u.get("total_claimed", 0), u.get("last_claim_date"),
                    u.get("first_name"), u.get("username"), u.get("last_claim_coins", 0),
                    u.get("current_coins", 0), u.get("login_date"), sess_stat,
                    u.get("custom_claim_amount", MIN_CUSTOM_CLAIM)
                ))
            except Exception:
                pass
        conn.commit()
    conn.close()

def get_db():
    conn = sqlite3.connect(DB_FILE, check_same_thread=False, timeout=15)
    conn.row_factory = sqlite3.Row
    return conn

def get_setting(key, default=None):
    with db_lock:
        conn = get_db()
        c = conn.cursor()
        c.execute("SELECT value FROM bot_settings WHERE key = ?", (key,))
        row = c.fetchone()
        conn.close()
        return row[0] if row else default

def set_setting(key, value):
    with db_lock:
        conn = get_db()
        c = conn.cursor()
        c.execute("INSERT OR REPLACE INTO bot_settings (key, value) VALUES (?, ?)", (key, str(value)))
        conn.commit()
        conn.close()
    trigger_cloud_backup_async()

def is_whitelisted(user_id, username=None):
    with db_lock:
        conn = get_db()
        c = conn.cursor()
        c.execute("SELECT user_id, username FROM access_whitelist WHERE user_id = ?", (user_id,))
        if c.fetchone():
            conn.close()
            return True
        if username:
            clean_user = username.lower().lstrip("@").strip()
            if clean_user:
                c.execute("SELECT id, user_id FROM access_whitelist WHERE LOWER(username) = ?", (clean_user,))
                row = c.fetchone()
                if row:
                    if not row[1] or row[1] == 0:
                        c.execute("UPDATE access_whitelist SET user_id = ? WHERE id = ?", (user_id, row[0]))
                        conn.commit()
                    conn.close()
                    return True
        conn.close()
        return False

def add_to_whitelist(target, added_by=ADMIN_ID):
    target_str = str(target).strip()
    clean_uname = None
    uid = None
    if target_str.isdigit():
        uid = int(target_str)
    else:
        clean_uname = target_str.lstrip("@").lower()

    now_str = datetime.now(BST).strftime("%Y-%m-%d %I:%M %p BST")
    with db_lock:
        conn = get_db()
        c = conn.cursor()
        if uid:
            c.execute("SELECT id FROM access_whitelist WHERE user_id = ?", (uid,))
            if not c.fetchone():
                c.execute("INSERT INTO access_whitelist (user_id, username, added_by, added_at) VALUES (?, ?, ?, ?)",
                          (uid, clean_uname, added_by, now_str))
        elif clean_uname:
            c.execute("SELECT id FROM access_whitelist WHERE LOWER(username) = ?", (clean_uname,))
            if not c.fetchone():
                c.execute("INSERT INTO access_whitelist (user_id, username, added_by, added_at) VALUES (?, ?, ?, ?)",
                          (0, clean_uname, added_by, now_str))
        conn.commit()
        conn.close()
    trigger_cloud_backup_async()
    return True

def remove_from_whitelist(target):
    target_str = str(target).strip()
    with db_lock:
        conn = get_db()
        c = conn.cursor()
        if target_str.isdigit():
            c.execute("DELETE FROM access_whitelist WHERE user_id = ?", (int(target_str),))
        else:
            clean_uname = target_str.lstrip("@").lower()
            c.execute("DELETE FROM access_whitelist WHERE LOWER(username) = ?", (clean_uname,))
        conn.commit()
        conn.close()
    trigger_cloud_backup_async()
    return True

def get_all_whitelisted():
    with db_lock:
        conn = get_db()
        c = conn.cursor()
        c.execute("SELECT * FROM access_whitelist ORDER BY id ASC")
        rows = [dict(r) for r in c.fetchall()]
        conn.close()
        return rows

# ================= REQUIRED CHANNELS (JOIN GATE) =================
def get_required_channels():
    with db_lock:
        conn = get_db()
        c = conn.cursor()
        c.execute("SELECT chat_id, title FROM required_channels ORDER BY added_at")
        rows = [dict(r) for r in c.fetchall()]
        conn.close()
    return rows

def add_required_channel(chat_ref, title=None):
    ref = str(chat_ref).strip()
    if ref.startswith("https://t.me/"):
        ref = "@" + ref.replace("https://t.me/", "").strip("/").split("/")[0]
    elif ref.startswith("t.me/"):
        ref = "@" + ref.replace("t.me/", "").strip("/").split("/")[0]
    elif not ref.startswith("@") and not ref.lstrip("-").isdigit():
        ref = "@" + ref
    ch_title = (title or ref).strip()
    with db_lock:
        conn = get_db()
        conn.execute(
            "INSERT OR REPLACE INTO required_channels (chat_id, title, added_at) VALUES (?, ?, ?)",
            (ref, ch_title, datetime.now(BST).strftime("%Y-%m-%d %H:%M:%S"))
        )
        conn.commit()
        conn.close()
    trigger_cloud_backup_async()
    return ref, ch_title

def remove_required_channel(chat_ref):
    ref = str(chat_ref).strip()
    if ref.startswith("https://t.me/"):
        ref = "@" + ref.replace("https://t.me/", "").strip("/").split("/")[0]
    elif ref.startswith("t.me/"):
        ref = "@" + ref.replace("t.me/", "").strip("/").split("/")[0]
    elif not ref.startswith("@") and not ref.lstrip("-").isdigit():
        ref = "@" + ref
    with db_lock:
        conn = get_db()
        conn.execute("DELETE FROM required_channels WHERE LOWER(chat_id) = LOWER(?)", (ref,))
        conn.commit()
        conn.close()
    trigger_cloud_backup_async()
    return ref

def check_required_channels(user_id):
    """Returns (all_joined, [(chat_id, title, joined)]) using live Telegram membership."""
    channels = get_required_channels()
    details = []
    all_joined = True
    for ch in channels:
        chat_ref = ch["chat_id"]
        joined = False
        try:
            member = bot.get_chat_member(chat_ref, user_id)
            joined = member.status in ("member", "administrator", "creator")
        except Exception:
            joined = False
        if not joined:
            all_joined = False
        details.append((chat_ref, ch.get("title") or chat_ref, joined))
    return all_joined, details

def get_channels_gate(user_id):
    """Returns (text, markup) when a normal user must join the channels, else None."""
    if not is_channel_gate_enabled():
        return None
    if is_admin(user_id) or is_whitelisted(user_id):
        return None
    channels = get_required_channels()
    if not channels:
        return None
    all_joined, details = check_required_channels(user_id)
    if all_joined:
        return None
    lines = [f"{'✅' if joined else '❌'} {title}" for _, title, joined in details]
    text = (
        f"{BRAND_HEADER}\n"
        f"{BRAND_DIVIDER}\n"
        "<blockquote>"
        "🛡️ <b>Channel Verification Required</b>\n\n"
        "◈ Join our official channel below to unlock <b>PRIME RYZE BOT</b>, then tap <b>✅ Verify & Enter</b>."
        "</blockquote>\n\n"
        + "\n".join(lines)
    )
    markup = InlineKeyboardMarkup()
    for chat_ref, title, joined in details:
        if not joined and str(chat_ref).startswith("@"):
            markup.row(InlineKeyboardButton(f"🚀 Join {title}", url=f"https://t.me/{str(chat_ref)[1:]}"))
    markup.row(InlineKeyboardButton("✅ Verify & Enter", callback_data="verify_channels", style="success"))
    return text, markup

def check_user_access(message_or_call):
    """
    Validates user authorization.
    Rules:
      1. ADMIN always has full unrestricted access.
      2. If bot_access_mode == 'public', everyone is granted access.
      3. If bot_access_mode == 'paused', only ADMIN & Whitelisted users are allowed.
    """
    user_id = message_or_call.from_user.id
    username = (message_or_call.from_user.username or "").strip()

    if is_admin(user_id):
        return True

    mode = get_setting("bot_access_mode", "public")
    if mode == "public":
        return True

    if is_whitelisted(user_id, username):
        return True

    # User is unauthorized when paused
    pause_msg = get_setting("pause_custom_message")
    if not pause_msg:
        pause_msg = (
            "⏸️ <b>PRIME RYZE BOT — Maintenance Mode</b>\n\n"
            "The bot is currently undergoing scheduled maintenance.\n"
            "Only authorized & whitelisted accounts can use the service right now."
        )

    markup = InlineKeyboardMarkup()
    markup.row(
        InlineKeyboardButton("🔄 Check Status", callback_data="check_pause_status"),
        InlineKeyboardButton("❌ Close", callback_data="close_message", style="danger")
    )

    if hasattr(message_or_call, "message"):  # CallbackQuery
        try:
            bot.answer_callback_query(message_or_call.id, "⚠️ Bot is currently paused for maintenance.", show_alert=True)
            bot.edit_message_text(pause_msg, message_or_call.message.chat.id, message_or_call.message.message_id, reply_markup=markup)
        except Exception:
            bot.send_message(message_or_call.message.chat.id, pause_msg, reply_markup=markup)
    else:  # Message
        bot.send_message(message_or_call.chat.id, pause_msg, reply_markup=markup)

    return False

_USER_SELECT_COLS = """
    user_id, msisdn, otp_token, access_token, refresh_token, expires_at,
    device_id, state, auto_claim, last_auto_claim, claim_times,
    streak_days, total_claimed, last_claim_date,
    first_name, username, last_claim_coins, current_coins, login_date, session_status, custom_claim_amount
"""

def _row_to_user_dict(row, persist_device_id=False):
    dev_id = row[6]
    if not dev_id:
        dev_id = str(uuid.uuid4())
        if persist_device_id:
            try:
                with db_lock:
                    conn_fix = get_db()
                    conn_fix.execute("UPDATE users SET device_id = ? WHERE user_id = ?", (dev_id, row[0]))
                    conn_fix.commit()
                    conn_fix.close()
            except Exception:
                pass
    access_tok = row[3]
    sess_status = row[19] if len(row) > 19 and row[19] else ("active" if access_tok else "logged_out")
    return {
        "user_id": row[0],
        "msisdn": row[1],
        "otp_token": row[2],
        "access_token": access_tok,
        "refresh_token": row[4],
        "expires_at": row[5],
        "device_id": dev_id,
        "state": row[7],
        "auto_claim": row[8] if row[8] is not None else 1,
        "last_auto_claim": row[9],
        "claim_times": row[10] or "00:00,12:00",
        "streak_days": row[11] or 0,
        "total_claimed": row[12] or 0,
        "last_claim_date": row[13] or "",
        "first_name": row[14] if len(row) > 14 else None,
        "username": row[15] if len(row) > 15 else None,
        "last_claim_coins": (row[16] or 0) if len(row) > 16 else 0,
        "current_coins": (row[17] or 0) if len(row) > 17 else 0,
        "login_date": row[18] if len(row) > 18 else None,
        "session_status": sess_status,
        "custom_claim_amount": (row[20] or MIN_CUSTOM_CLAIM) if len(row) > 20 else MIN_CUSTOM_CLAIM
    }

def get_all_users():
    with db_lock:
        conn = get_db()
        c = conn.cursor()
        c.execute(f"SELECT {_USER_SELECT_COLS} FROM users")
        rows = c.fetchall()
        conn.close()
    return [_row_to_user_dict(row) for row in rows]

# ================= MULTI-SIM MANAGEMENT ENGINE =================
def get_user_sims(user_id, include_logged_out=False):
    with db_lock:
        conn = get_db()
        c = conn.cursor()
        if include_logged_out:
            c.execute("SELECT * FROM sim_accounts WHERE user_id = ? ORDER BY is_active DESC, id ASC", (user_id,))
        else:
            c.execute(
                "SELECT * FROM sim_accounts WHERE user_id = ? AND access_token IS NOT NULL AND COALESCE(session_status, 'active') = 'active' ORDER BY is_active DESC, id ASC",
                (user_id,)
            )
        rows = [dict(r) for r in c.fetchall()]
        conn.close()
        return rows

def get_max_sim_limit():
    try:
        val = get_setting("max_sim_limit", "4")
        return int(val)
    except Exception:
        return 4

def get_max_custom_claim_limit(user_id=None):
    if user_id and is_admin(user_id):
        return MAX_ADMIN_CLAIM
    try:
        val = int(get_setting("max_custom_claim_limit", str(DEFAULT_USER_MAX_CLAIM)))
        return max(MIN_CUSTOM_CLAIM, min(val, MAX_USER_CLAIM_CAP))
    except Exception:
        return DEFAULT_USER_MAX_CLAIM

def get_user_claim_target(user):
    uid = user.get("user_id") if isinstance(user, dict) else None
    max_lim = get_max_custom_claim_limit(uid)
    if not isinstance(user, dict):
        return MIN_CUSTOM_CLAIM
    try:
        amt = int(user.get("custom_claim_amount") or MIN_CUSTOM_CLAIM)
    except Exception:
        amt = MIN_CUSTOM_CLAIM
    return max(MIN_CUSTOM_CLAIM, min(amt, max_lim))

def is_daily_lock_enabled():
    try:
        return get_setting("daily_lock_enabled", "0") == "1"
    except Exception:
        return False

def get_rewardwon_replay_count():
    try:
        val = int(get_setting("rewardwon_replay_count", "1"))
        return max(1, min(val, 10))
    except Exception:
        return 1

def save_cached_spin_rule(msisdn, rule_name, meta):
    norm = normalize_msisdn(msisdn)
    if not norm or not rule_name:
        return
    try:
        with db_lock:
            conn = get_db()
            conn.execute("""
                INSERT OR REPLACE INTO cached_spin_rules (
                    msisdn, rule_name, template_id, rule_id, offer_id, org_id,
                    type_code, reward_type, quad_res, last_session_id, last_activity_id, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                norm,
                rule_name,
                str(meta.get("template_id") or ""),
                str(meta.get("rule_id") or ""),
                str(meta.get("offer_id") or ""),
                str(meta.get("org_id") or "214"),
                int(meta.get("type_code") or 2),
                int(meta.get("reward_type") or 3),
                int(meta.get("quad_res") if meta.get("quad_res") is not None else 6),
                str(meta.get("session_id") or ""),
                str(meta.get("activity_id") or ""),
                datetime.now(BST).strftime("%Y-%m-%d %H:%M:%S")
            ))
            conn.commit()
            conn.close()
    except Exception:
        pass

def get_cached_spin_rules(msisdn):
    norm = normalize_msisdn(msisdn)
    if not norm:
        return {}
    try:
        with db_lock:
            conn = get_db()
            c = conn.cursor()
            c.execute("SELECT * FROM cached_spin_rules WHERE msisdn = ?", (norm,))
            rows = [dict(r) for r in c.fetchall()]
            conn.close()
        return {r["rule_name"]: r for r in rows}
    except Exception:
        return {}

def add_or_update_sim(user_id, msisdn, access_token, refresh_token, expires_at=None, device_id=None, otp_token=None):
    with db_lock:
        conn = get_db()
        c = conn.cursor()
        now_str = datetime.now(BST).strftime("%Y-%m-%d %I:%M %p")
        c.execute("SELECT id, current_coins, total_claimed, streak_days, last_claim_date FROM sim_accounts WHERE msisdn = ?", (msisdn,))
        row = c.fetchone()
        if row:
            c.execute("""
                UPDATE sim_accounts SET user_id = ?, access_token = ?, refresh_token = ?,
                expires_at = ?, device_id = COALESCE(?, device_id), otp_token = COALESCE(?, otp_token),
                is_active = 1, session_status = 'active' WHERE msisdn = ?
            """, (user_id, access_token, refresh_token, expires_at, device_id, otp_token, msisdn))
        else:
            c.execute("""
                INSERT INTO sim_accounts (
                    user_id, msisdn, otp_token, access_token, refresh_token, expires_at,
                    device_id, is_active, created_at, session_status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, 1, ?, 'active')
            """, (user_id, msisdn, otp_token, access_token, refresh_token, expires_at, device_id, now_str))
        c.execute("UPDATE sim_accounts SET is_active = 0 WHERE user_id = ? AND msisdn != ?", (user_id, msisdn))

        # Keep users table synced with currently active SIM
        c.execute("SELECT user_id FROM users WHERE user_id = ?", (user_id,))
        if not c.fetchone():
            c.execute("""
                INSERT INTO users (user_id, msisdn, access_token, refresh_token, expires_at, device_id, otp_token, session_status)
                VALUES (?, ?, ?, ?, ?, ?, ?, 'active')
            """, (user_id, msisdn, access_token, refresh_token, expires_at, device_id, otp_token))
        else:
            c.execute("""
                UPDATE users SET msisdn = ?, access_token = ?, refresh_token = ?, expires_at = ?,
                device_id = COALESCE(?, device_id), otp_token = COALESCE(?, otp_token),
                session_status = 'active' WHERE user_id = ?
            """, (msisdn, access_token, refresh_token, expires_at, device_id, otp_token, user_id))
        conn.commit()
        conn.close()
    clear_expired_session_alert(user_id, msisdn)
    trigger_cloud_backup_async()

def update_sim_tokens(user_id, msisdn, access_token, refresh_token, expires_at=None):
    """Persists refreshed tokens for the matching SIM without hijacking another active SIM."""
    if not access_token:
        return
    with db_lock:
        conn = get_db()
        c = conn.cursor()
        if msisdn:
            c.execute("""
                UPDATE sim_accounts SET access_token = ?, refresh_token = COALESCE(?, refresh_token),
                expires_at = COALESCE(?, expires_at), session_status = 'active'
                WHERE user_id = ? AND msisdn = ?
            """, (access_token, refresh_token, expires_at, user_id, msisdn))
            c.execute("""
                UPDATE users SET access_token = ?, refresh_token = COALESCE(?, refresh_token),
                expires_at = COALESCE(?, expires_at), session_status = 'active'
                WHERE user_id = ? AND msisdn = ?
            """, (access_token, refresh_token, expires_at, user_id, msisdn))
        else:
            c.execute("""
                UPDATE users SET access_token = ?, refresh_token = COALESCE(?, refresh_token),
                expires_at = COALESCE(?, expires_at), session_status = 'active'
                WHERE user_id = ?
            """, (access_token, refresh_token, expires_at, user_id))
        conn.commit()
        conn.close()
    clear_expired_session_alert(user_id, msisdn)
    trigger_cloud_backup_async()

def switch_active_sim(user_id, msisdn):
    with db_lock:
        conn = get_db()
        c = conn.cursor()
        c.execute(
            "SELECT * FROM sim_accounts WHERE user_id = ? AND msisdn = ? AND access_token IS NOT NULL AND COALESCE(session_status, 'active') = 'active'",
            (user_id, msisdn)
        )
        sim = c.fetchone()
        if not sim:
            conn.close()
            return False
        sim = dict(sim)
        c.execute("UPDATE sim_accounts SET is_active = 0 WHERE user_id = ?", (user_id,))
        c.execute("UPDATE sim_accounts SET is_active = 1 WHERE user_id = ? AND msisdn = ?", (user_id, msisdn))
        c.execute("""
            UPDATE users SET msisdn = ?, access_token = ?, refresh_token = ?, expires_at = ?,
            device_id = COALESCE(?, device_id), otp_token = ?,
            current_coins = CASE WHEN ? > 0 THEN ? ELSE current_coins END,
            session_status = 'active'
            WHERE user_id = ?
        """, (
            sim['msisdn'], sim['access_token'], sim['refresh_token'], sim.get('expires_at'),
            sim.get('device_id'), sim.get('otp_token'),
            sim.get('current_coins') or 0, sim.get('current_coins') or 0, user_id
        ))
        conn.commit()
        conn.close()
    trigger_cloud_backup_async()
    return True

def delete_sim_account(user_id, msisdn):
    with db_lock:
        conn = get_db()
        c = conn.cursor()
        c.execute("DELETE FROM sim_accounts WHERE user_id = ? AND msisdn = ?", (user_id, msisdn))
        c.execute("DELETE FROM expired_session_alerts WHERE user_id = ? AND msisdn = ?", (user_id, str(msisdn or "unknown")))
        c.execute(
            "SELECT * FROM sim_accounts WHERE user_id = ? AND access_token IS NOT NULL AND COALESCE(session_status, 'active') = 'active' ORDER BY id ASC LIMIT 1",
            (user_id,)
        )
        next_sim = c.fetchone()
        if next_sim:
            next_sim = dict(next_sim)
            c.execute("UPDATE sim_accounts SET is_active = 1 WHERE id = ?", (next_sim['id'],))
            c.execute("""
                UPDATE users SET msisdn = ?, access_token = ?, refresh_token = ?, expires_at = ?,
                device_id = COALESCE(?, device_id), otp_token = ?, session_status = 'active'
                WHERE user_id = ?
            """, (next_sim['msisdn'], next_sim['access_token'], next_sim['refresh_token'], next_sim.get('expires_at'), next_sim.get('device_id'), next_sim.get('otp_token'), user_id))
        else:
            c.execute("""
                UPDATE users SET msisdn = NULL, access_token = NULL, refresh_token = NULL,
                expires_at = NULL, otp_token = NULL, session_status = 'logged_out' WHERE user_id = ?
            """, (user_id,))
        conn.commit()
        conn.close()
    trigger_cloud_backup_async()

def get_all_active_sim_accounts():
    with db_lock:
        conn = get_db()
        c = conn.cursor()
        c.execute("""
            SELECT s.user_id, s.msisdn, s.access_token, s.refresh_token, s.expires_at, s.device_id,
                   s.otp_token, s.is_active,
                   COALESCE(NULLIF(s.current_coins, 0), u.current_coins, 0) AS current_coins,
                   COALESCE(NULLIF(s.total_claimed, 0), u.total_claimed, 0) AS total_claimed,
                   COALESCE(NULLIF(s.streak_days, 0), u.streak_days, 0) AS streak_days,
                   COALESCE(s.last_claim_date, u.last_claim_date) AS last_claim_date,
                   u.username, u.first_name, COALESCE(u.auto_claim, 1) AS auto_claim,
                   COALESCE(s.session_status, 'active') AS session_status,
                   COALESCE(u.custom_claim_amount, 1500000) AS custom_claim_amount
            FROM sim_accounts s
            LEFT JOIN users u ON s.user_id = u.user_id
            WHERE s.access_token IS NOT NULL
              AND COALESCE(s.session_status, 'active') = 'active'
              AND COALESCE(u.auto_claim, 1) != 0
        """)
        rows = [dict(r) for r in c.fetchall()]
        conn.close()
        return rows

def get_claimable_accounts():
    """Returns all connected SIM accounts eligible for claiming, plus legacy active users."""
    sims = get_all_active_sim_accounts()
    seen_keys = {(s.get("user_id"), s.get("msisdn")) for s in sims}
    seen_msisdns = {s.get("msisdn") for s in sims if s.get("msisdn")}

    with db_lock:
        conn = get_db()
        c = conn.cursor()
        c.execute("SELECT user_id, msisdn, session_status FROM sim_accounts")
        known_sims = {(r[0], r[1]): r[2] for r in c.fetchall()}
        conn.close()

    for u in get_all_logged_in_users():
        key = (u.get("user_id"), u.get("msisdn"))
        if key in seen_keys:
            continue
        if u.get("msisdn") and u.get("msisdn") in seen_msisdns:
            continue
        if known_sims.get(key) in ("expired", "logged_out"):
            continue
        sims.append(u)
    return sims

def get_logged_out_accounts():
    """Returns SIMs / users whose session is logged out or expired (not to be claimed)."""
    items = []
    seen = set()
    with db_lock:
        conn = get_db()
        c = conn.cursor()
        c.execute("""
            SELECT s.user_id, s.msisdn, s.session_status, u.username, u.first_name,
                   COALESCE(NULLIF(s.current_coins, 0), u.current_coins, 0) AS current_coins
            FROM sim_accounts s
            LEFT JOIN users u ON s.user_id = u.user_id
            WHERE s.access_token IS NULL OR COALESCE(s.session_status, 'active') != 'active'
        """)
        for r in c.fetchall():
            d = dict(r)
            key = (d.get("user_id"), d.get("msisdn"))
            if d.get("msisdn") and key not in seen:
                seen.add(key)
                items.append(d)

        c.execute("""
            SELECT user_id, msisdn, session_status, username, first_name, current_coins
            FROM users
            WHERE access_token IS NULL
        """)
        for r in c.fetchall():
            d = dict(r)
            key = (d.get("user_id"), d.get("msisdn"))
            # Avoid duplicating users who already have an active or listed SIM
            if key in seen:
                continue
            c.execute("SELECT 1 FROM sim_accounts WHERE user_id = ?", (d["user_id"],))
            if c.fetchone():
                continue
            seen.add(key)
            items.append(d)
        conn.close()
    return items

def compute_fleet_totals(users=None):
    """Computes accurate fleet balance and lifetime harvested without multi-SIM clobbering."""
    if users is None:
        users = get_all_users()
    total_harvested = sum((u.get("total_claimed") or 0) for u in users)

    with db_lock:
        conn = get_db()
        c = conn.cursor()
        c.execute("""
            SELECT s.user_id, s.msisdn, s.current_coins
            FROM sim_accounts s
            WHERE s.access_token IS NOT NULL AND COALESCE(s.session_status, 'active') = 'active'
        """)
        active_sim_rows = c.fetchall()
        conn.close()

    user_active_sim_map = {}
    fleet_coins = 0
    for uid, msisdn, s_coins in active_sim_rows:
        user_active_sim_map.setdefault(uid, []).append(s_coins or 0)

    for u in users:
        uid = u.get("user_id")
        if uid in user_active_sim_map:
            sim_coins_list = user_active_sim_map[uid]
            # If per-SIM coins weren't populated yet on single SIM, fall back to user's current_coins
            if len(sim_coins_list) == 1 and sim_coins_list[0] == 0 and (u.get("current_coins") or 0) > 0:
                fleet_coins += (u.get("current_coins") or 0)
            else:
                fleet_coins += sum(sim_coins_list)
        else:
            fleet_coins += (u.get("current_coins") or 0)

    return fleet_coins, total_harvested

def mark_expired_session_alert(user_id, msisdn):
    """Records session expiration alert; returns True only on the first alert before re-login."""
    key_msisdn = str(msisdn or "unknown")
    with db_lock:
        conn = get_db()
        c = conn.cursor()
        c.execute("INSERT OR IGNORE INTO expired_session_alerts (user_id, msisdn) VALUES (?, ?)", (user_id, key_msisdn))
        first_alert = (c.rowcount == 1)
        conn.commit()
        conn.close()
    return first_alert

def clear_expired_session_alert(user_id, msisdn=None):
    with db_lock:
        conn = get_db()
        if msisdn:
            conn.execute("DELETE FROM expired_session_alerts WHERE user_id = ? AND msisdn = ?", (user_id, str(msisdn)))
        else:
            conn.execute("DELETE FROM expired_session_alerts WHERE user_id = ?", (user_id,))
        conn.commit()
        conn.close()

def invalidate_expired_session(user, notify_user=True, notify_admin=True):
    """
    Marks a dead/expired Ryze session as logged out in both sim_accounts and users
    (preserving user balances, lifetime totals, streaks, and device_id) and alerts once.
    """
    if not isinstance(user, dict):
        return False
    user_id = user.get("user_id")
    msisdn = user.get("msisdn")
    if not user_id:
        return False

    with db_lock:
        conn = get_db()
        c = conn.cursor()
        if msisdn:
            c.execute("""
                UPDATE sim_accounts SET access_token = NULL, refresh_token = NULL,
                expires_at = NULL, otp_token = NULL, is_active = 0, session_status = 'expired'
                WHERE user_id = ? AND msisdn = ?
            """, (user_id, msisdn))
        else:
            c.execute("""
                UPDATE sim_accounts SET access_token = NULL, refresh_token = NULL,
                expires_at = NULL, otp_token = NULL, is_active = 0, session_status = 'expired'
                WHERE user_id = ?
            """, (user_id,))

        c.execute(
            "SELECT * FROM sim_accounts WHERE user_id = ? AND access_token IS NOT NULL AND COALESCE(session_status, 'active') = 'active' ORDER BY id ASC LIMIT 1",
            (user_id,)
        )
        next_sim = c.fetchone()
        if next_sim:
            next_sim = dict(next_sim)
            c.execute("UPDATE sim_accounts SET is_active = 1 WHERE id = ?", (next_sim["id"],))
            c.execute("""
                UPDATE users SET msisdn = ?, access_token = ?, refresh_token = ?, expires_at = ?,
                device_id = COALESCE(?, device_id), otp_token = ?, session_status = 'active'
                WHERE user_id = ?
            """, (next_sim["msisdn"], next_sim["access_token"], next_sim["refresh_token"],
                  next_sim.get("expires_at"), next_sim.get("device_id"), next_sim.get("otp_token"), user_id))
        else:
            c.execute("""
                UPDATE users SET access_token = NULL, refresh_token = NULL,
                expires_at = NULL, otp_token = NULL, state = NULL, session_status = 'expired'
                WHERE user_id = ?
            """, (user_id,))
        conn.commit()
        conn.close()

    # Keep backup JSON aligned with cleared tokens
    fresh_u = get_user(user_id)
    if fresh_u:
        save_backup_user(user_id, fresh_u)
    trigger_cloud_backup_async()

    first_alert = mark_expired_session_alert(user_id, msisdn)
    if first_alert:
        if notify_user:
            notify_user_session_expired(user)
        if notify_admin:
            notify_admin_logout(
                fresh_u or user,
                action="Session Expired / Logged Out on Ryze",
                msisdn=msisdn or (fresh_u.get("msisdn") if fresh_u else None)
            )
    return first_alert

def sync_sim_and_user_coins(user_id, msisdn, coins):
    """Saves non-null live coin balance to both sim_accounts and (if active) users."""
    if coins is None:
        return
    try:
        coins_val = int(coins)
    except Exception:
        return
    with db_lock:
        conn = get_db()
        c = conn.cursor()
        if msisdn:
            c.execute("UPDATE sim_accounts SET current_coins = ? WHERE user_id = ? AND msisdn = ?", (coins_val, user_id, msisdn))
            c.execute("UPDATE users SET current_coins = ? WHERE user_id = ? AND (msisdn = ? OR msisdn IS NULL)", (coins_val, user_id, msisdn))
        else:
            c.execute("UPDATE users SET current_coins = ? WHERE user_id = ?", (coins_val, user_id))
        conn.commit()
        conn.close()
    fresh_u = get_user(user_id)
    if fresh_u:
        save_backup_user(user_id, fresh_u)
    trigger_cloud_backup_async()

# ================= 100% PERSISTENT CLOUD DATABASE SYNC =================
# Solves Render's ephemeral container wipes. Syncs to GitHub Gist API permanently.

cloud_push_state_lock = threading.Lock()
cloud_push_running = False
cloud_push_pending = False

GIST_DESCRIPTION = "Prime Ryze Bot Cloud Database Store (Persistent)"
_gist_id_cache = GIST_ID

# Every table that exists in the DB must be in the snapshot, so a redeploy
# restores ALL user data, not just login sessions.
SNAPSHOT_TABLES = (
    "users", "sim_accounts", "bot_settings", "access_whitelist",
    "required_channels", "daily_claim_records", "expired_session_alerts",
    "cached_spin_rules",
)
# Periodic safety-net backup (in addition to backup-on-change): even if a
# change path forgets to trigger a backup, the snapshot is at most this old.
try:
    CLOUD_BACKUP_INTERVAL_SECONDS = max(60, int(os.environ.get("CLOUD_BACKUP_INTERVAL_SECONDS", "900") or 900))
except Exception:
    CLOUD_BACKUP_INTERVAL_SECONDS = 900
_cloud_backup_failures = 0
_cloud_backup_last_success = None
_periodic_backup_started = False

def _snapshot_checksum(data):
    body = {k: v for k, v in data.items() if k != "checksum_sha256"}
    canonical = json.dumps(body, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

def _validate_snapshot(data):
    """Return (ok, reason). Old snapshots without a checksum are accepted;
    a present-but-wrong checksum means corruption/tampering -> reject."""
    if not isinstance(data, dict):
        return False, "snapshot is not a JSON object"
    if "users" in data and not isinstance(data["users"], dict):
        return False, "users is not an object"
    if "bot_settings" in data and not isinstance(data["bot_settings"], dict):
        return False, "bot_settings is not an object"
    for table in SNAPSHOT_TABLES:
        if table in ("users", "bot_settings"):
            continue
        if table in data and not isinstance(data[table], list):
            return False, f"{table} is not a list"
    checksum = data.get("checksum_sha256")
    if checksum:
        if checksum != _snapshot_checksum(data):
            return False, "checksum mismatch (snapshot corrupt or tampered)"
    return True, ""

def _expected_row_counts(data):
    counts = {}
    for table in SNAPSHOT_TABLES:
        value = data.get(table)
        if isinstance(value, (dict, list)):
            counts[table] = len(value)
    # Whitelist restore dedupes by user_id/username, so count distinct keys.
    wl = data.get("access_whitelist") or []
    if isinstance(wl, list):
        keys = set()
        for w in wl:
            if isinstance(w, dict):
                keys.add(("uid", w["user_id"]) if w.get("user_id")
                         else ("uname", str(w.get("username") or "").lower()))
        counts["access_whitelist"] = len([k for k in keys if k[1]])
    return counts

def _verify_restored_db(cursor, data):
    """Integrity check inside the restore transaction, before commit.
    Returns a list of problems (empty = safe to commit)."""
    problems = []
    try:
        row = cursor.execute("PRAGMA integrity_check").fetchone()
        if not row or row[0] != "ok":
            problems.append(f"integrity_check={row[0] if row else 'no result'}")
    except Exception as e:
        problems.append(f"integrity_check error: {e}")
    for table, expected in _expected_row_counts(data).items():
        if expected == 0:
            continue
        try:
            actual = cursor.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        except Exception as e:
            problems.append(f"{table} count error: {e}")
            continue
        if actual < expected:
            problems.append(f"{table}: restored {actual} rows, snapshot had {expected}")
    return problems

def _gist_headers():
    return {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json"
    }

def resolve_gist_id(create=False):
    """Return the cloud-backup Gist id.

    Uses GIST_ID env when set. Otherwise, when only GITHUB_TOKEN is set,
    finds the existing backup Gist on the account (by description/file name)
    so a redeploy reuses it instead of orphaning the sessions, and creates a
    secret Gist on first use when create=True. The token needs the `gist`
    scope. Returns "" when cloud backup is not configured/available.
    """
    global _gist_id_cache
    if _gist_id_cache:
        return _gist_id_cache
    if not GITHUB_TOKEN:
        return ""
    try:
        r = requests.get("https://api.github.com/gists?per_page=100",
                         headers=_gist_headers(), timeout=12)
        if r.status_code == 200:
            for g in r.json():
                files = g.get("files") or {}
                if g.get("description") == GIST_DESCRIPTION or "ryze_cloud_db.json" in files:
                    _gist_id_cache = g.get("id", "")
                    if _gist_id_cache:
                        print(f"[CloudDB] Reusing existing backup Gist {_gist_id_cache} "
                              f"(set GIST_ID={_gist_id_cache} in Railway to skip discovery).")
                        return _gist_id_cache
        elif r.status_code in (401, 403):
            print(f"[CloudDB] Gist discovery rejected (HTTP {r.status_code}) - "
                  "check GITHUB_TOKEN has the 'gist' scope.")
            return ""
    except Exception as e:
        print(f"[CloudDB] Gist discovery error: {e}.")
        return ""
    if create:
        try:
            body = {
                "description": GIST_DESCRIPTION,
                "public": False,
                "files": {"ryze_cloud_db.json": {"content": "{}"}}
            }
            r = requests.post("https://api.github.com/gists", json=body,
                              headers=_gist_headers(), timeout=12)
            if r.status_code == 201:
                _gist_id_cache = r.json().get("id", "")
                print(f"[CloudDB] Created secret backup Gist {_gist_id_cache} - "
                      f"set GIST_ID={_gist_id_cache} in Railway variables.")
                return _gist_id_cache
            print(f"[CloudDB] Gist create returned HTTP {r.status_code} - "
                  "check GITHUB_TOKEN has the 'gist' scope.")
        except Exception as e:
            print(f"[CloudDB] Gist create error: {e}.")
    return ""

def log_persistence_status():
    gist_on = bool(GITHUB_TOKEN)
    print(f"[Storage] DATA_DIR={DATA_DIR} volume={'yes' if ON_PERSISTENT_VOLUME else 'no'} "
          f"gist_backup={'configured' if gist_on else 'off'}")
    if not ON_PERSISTENT_VOLUME and not gist_on:
        print("[Storage] ⚠️ EPHEMERAL STORAGE: no Railway Volume and no GITHUB_TOKEN - "
              "every redeploy will wipe all user login sessions. Attach a Railway "
              "Volume mounted at /data and/or set GITHUB_TOKEN (gist scope).")

def cloud_pull_database():
    """Pulls latest JSON snapshot from GitHub Gist and restores SQLite database."""
    log_persistence_status()
    gist_id = resolve_gist_id(create=False)
    if not gist_id:
        # No cloud backup: if the DB is empty but a full local snapshot
        # survived (e.g. volume kept, DB file lost), restore from it.
        local = _load_backup_file()
        if local.get("users"):
            try:
                with db_lock:
                    conn = get_db()
                    existing = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
                    conn.close()
                if existing == 0 and _restore_data_into_db(local):
                    print(f"[Storage] Restored {len(local['users'])} users from local snapshot {BACKUP_FILE}.")
                    return
            except Exception as e:
                print(f"[Storage] Local snapshot restore failed: {e}.")
        print(f"[Storage] Using local database at {DB_FILE}")
        return

    print("[CloudDB] Syncing database from remote Cloud Gist...")
    url = f"https://api.github.com/gists/{gist_id}"
    try:
        r = requests.get(url, headers=_gist_headers(), timeout=12)
        if r.status_code == 200:
            gist_data = r.json()
            files = gist_data.get("files", {})
            file_obj = files.get("ryze_cloud_db.json") or (list(files.values())[0] if files else None)
            if file_obj and "content" in file_obj:
                raw_content = file_obj["content"]
                if file_obj.get("truncated") and file_obj.get("raw_url"):
                    # Gist API truncates files >1MB; fetch the full snapshot.
                    raw_r = requests.get(file_obj["raw_url"], headers=_gist_headers(), timeout=20)
                    if raw_r.status_code == 200:
                        raw_content = raw_r.text
                data = json.loads(raw_content)
                if not data.get("users") and not data.get("sim_accounts"):
                    print("[CloudDB] Backup Gist is empty - keeping local database as-is.")
                    return
                if not _restore_data_into_db(data):
                    print("[CloudDB] ❌ Cloud snapshot REJECTED by integrity check - "
                          "keeping local database as-is.")
                    return
                try:
                    _atomic_write_text(BACKUP_FILE, raw_content)
                except Exception:
                    pass
                print(f"[CloudDB] ✅ Successfully restored from Cloud Gist! ({len(data.get('users', {}))} users)")
                return
        print(f"[CloudDB] Warning: Cloud pull returned HTTP {r.status_code}.")
    except Exception as e:
        print(f"[CloudDB] Cloud pull network error: {e}.")

def _restore_data_into_db(data):
    """Merge a snapshot into the DB. Returns True only if the snapshot
    validated and the restored DB passed integrity checks; on any failure
    nothing is committed (rollback) and False is returned."""
    ok, reason = _validate_snapshot(data)
    if not ok:
        print(f"[CloudDB] ❌ Snapshot validation failed: {reason}.")
        return False
    with db_lock:
        conn = get_db()
        c = conn.cursor()
        try:
            return _restore_data_into_db_inner(conn, c, data)
        except Exception as e:
            conn.rollback()
            conn.close()
            print(f"[CloudDB] ❌ Restore failed, rolled back: {e}.")
            return False

def _restore_data_into_db_inner(conn, c, data):

        # Restore users
        users_map = data.get("users", {})
        for uid_str, u in users_map.items():
            uid = int(u.get("user_id") or uid_str)
            sess_stat = u.get("session_status") or ("active" if u.get("access_token") else "logged_out")
            c.execute("SELECT user_id FROM users WHERE user_id = ?", (uid,))
            if not c.fetchone():
                c.execute("""
                    INSERT INTO users (
                        user_id, msisdn, otp_token, access_token, refresh_token, expires_at,
                        device_id, state, auto_claim, last_auto_claim, claim_times,
                        streak_days, total_claimed, last_claim_date,
                        first_name, username, last_claim_coins, current_coins, login_date, session_status, custom_claim_amount
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    uid, u.get("msisdn"), u.get("otp_token"), u.get("access_token"),
                    u.get("refresh_token"), u.get("expires_at"), u.get("device_id"), u.get("state"),
                    u.get("auto_claim", 1), u.get("last_auto_claim"), u.get("claim_times", "00:00,12:00"),
                    u.get("streak_days", 0), u.get("total_claimed", 0), u.get("last_claim_date"),
                    u.get("first_name"), u.get("username"), u.get("last_claim_coins", 0),
                    u.get("current_coins", 0), u.get("login_date"), sess_stat,
                    u.get("custom_claim_amount", MIN_CUSTOM_CLAIM)
                ))
            else:
                if sess_stat in ("expired", "logged_out") and not u.get("access_token"):
                    c.execute("""
                        UPDATE users SET
                            msisdn = COALESCE(?, msisdn),
                            access_token = NULL,
                            refresh_token = NULL,
                            expires_at = NULL,
                            device_id = COALESCE(?, device_id),
                            auto_claim = COALESCE(?, auto_claim),
                            total_claimed = MAX(total_claimed, ?),
                            current_coins = CASE WHEN ? > 0 THEN ? ELSE current_coins END,
                            session_status = ?
                        WHERE user_id = ?
                    """, (
                        u.get("msisdn"), u.get("device_id"), u.get("auto_claim", 1),
                        u.get("total_claimed", 0), u.get("current_coins", 0), u.get("current_coins", 0),
                        sess_stat, uid
                    ))
                else:
                    c.execute("""
                        UPDATE users SET
                            msisdn = COALESCE(?, msisdn),
                            access_token = COALESCE(?, access_token),
                            refresh_token = COALESCE(?, refresh_token),
                            expires_at = COALESCE(?, expires_at),
                            device_id = COALESCE(?, device_id),
                            auto_claim = COALESCE(?, auto_claim),
                            total_claimed = MAX(total_claimed, ?),
                            current_coins = CASE WHEN ? > 0 THEN ? ELSE current_coins END,
                            session_status = ?
                        WHERE user_id = ?
                    """, (
                        u.get("msisdn"), u.get("access_token"), u.get("refresh_token"),
                        u.get("expires_at"), u.get("device_id"), u.get("auto_claim", 1),
                        u.get("total_claimed", 0), u.get("current_coins", 0), u.get("current_coins", 0),
                        sess_stat, uid
                    ))

        # Restore multi-sim accounts
        sims_list = data.get("sim_accounts", [])
        for s in sims_list:
            s_stat = s.get("session_status") or ("active" if s.get("access_token") else "logged_out")
            c.execute("SELECT id FROM sim_accounts WHERE msisdn = ?", (s["msisdn"],))
            if not c.fetchone():
                c.execute("""
                    INSERT INTO sim_accounts (
                        user_id, msisdn, otp_token, access_token, refresh_token, expires_at,
                        device_id, is_active, created_at, current_coins, total_claimed,
                        streak_days, last_claim_date, last_claim_coins, last_auto_claim, session_status
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    s["user_id"], s["msisdn"], s.get("otp_token"), s.get("access_token"),
                    s.get("refresh_token"), s.get("expires_at"), s.get("device_id"),
                    s.get("is_active", 1), s.get("created_at"), s.get("current_coins", 0),
                    s.get("total_claimed", 0), s.get("streak_days", 0), s.get("last_claim_date"),
                    s.get("last_claim_coins", 0), s.get("last_auto_claim"), s_stat
                ))
            else:
                c.execute("""
                    UPDATE sim_accounts SET
                        access_token = ?,
                        refresh_token = ?,
                        expires_at = ?,
                        device_id = COALESCE(?, device_id),
                        is_active = ?,
                        current_coins = CASE WHEN ? > 0 THEN ? ELSE current_coins END,
                        total_claimed = MAX(COALESCE(total_claimed, 0), ?),
                        streak_days = MAX(COALESCE(streak_days, 0), ?),
                        last_claim_date = COALESCE(?, last_claim_date),
                        session_status = ?
                    WHERE msisdn = ?
                """, (
                    s.get("access_token"), s.get("refresh_token"), s.get("expires_at"),
                    s.get("device_id"), s.get("is_active", 1),
                    s.get("current_coins", 0), s.get("current_coins", 0),
                    s.get("total_claimed", 0), s.get("streak_days", 0),
                    s.get("last_claim_date"), s_stat, s["msisdn"]
                ))

        # Ensure any active user from cloud has a matching sim_accounts record
        c.execute("""
            SELECT user_id, msisdn, otp_token, access_token, refresh_token, expires_at,
                   device_id, login_date, current_coins, total_claimed, streak_days,
                   last_claim_date, last_claim_coins, last_auto_claim
            FROM users WHERE msisdn IS NOT NULL AND access_token IS NOT NULL
        """)
        for u_row in c.fetchall():
            (u_uid, u_msisdn, u_otok, u_atok, u_rtok, u_exp, u_dev, u_logd,
             u_coins, u_tot, u_strk, u_ldate, u_lcoins, u_lauto) = u_row
            c.execute("SELECT id FROM sim_accounts WHERE msisdn = ?", (u_msisdn,))
            if not c.fetchone():
                c.execute("""
                    INSERT INTO sim_accounts (
                        user_id, msisdn, otp_token, access_token, refresh_token, expires_at,
                        device_id, is_active, created_at, current_coins, total_claimed,
                        streak_days, last_claim_date, last_claim_coins, last_auto_claim, session_status
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, 1, ?, ?, ?, ?, ?, ?, ?, 'active')
                """, (
                    u_uid, u_msisdn, u_otok, u_atok, u_rtok, u_exp, u_dev,
                    u_logd or "Auto-Migrated", u_coins or 0, u_tot or 0,
                    u_strk or 0, u_ldate, u_lcoins or 0, u_lauto
                ))

        # Restore settings
        settings_map = data.get("bot_settings", {})
        for k, v in settings_map.items():
            c.execute("INSERT OR REPLACE INTO bot_settings (key, value) VALUES (?, ?)", (k, str(v)))

        # Restore whitelist
        wl_list = data.get("access_whitelist", [])
        for w in wl_list:
            w_uid = w.get("user_id")
            w_uname = w.get("username")
            if w_uid:
                c.execute("SELECT id FROM access_whitelist WHERE user_id = ?", (w_uid,))
                if not c.fetchone():
                    c.execute("INSERT INTO access_whitelist (user_id, username, added_by, added_at) VALUES (?, ?, ?, ?)",
                              (w_uid, w_uname, w.get("added_by", ADMIN_ID), w.get("added_at")))
            elif w_uname:
                c.execute("SELECT id FROM access_whitelist WHERE LOWER(username) = ?", (w_uname.lower(),))
                if not c.fetchone():
                    c.execute("INSERT INTO access_whitelist (user_id, username, added_by, added_at) VALUES (?, ?, ?, ?)",
                              (0, w_uname.lower(), w.get("added_by", ADMIN_ID), w.get("added_at")))

        # Restore required channels / claim records / expired alerts (v2.3+ snapshots)
        for ch in data.get("required_channels", []):
            if ch.get("chat_id"):
                c.execute("INSERT OR REPLACE INTO required_channels (chat_id, title, added_at) VALUES (?, ?, ?)",
                          (ch["chat_id"], ch.get("title"), ch.get("added_at")))
        for rec in data.get("daily_claim_records", []):
            if rec.get("msisdn") and rec.get("claim_date"):
                c.execute("""INSERT OR REPLACE INTO daily_claim_records
                             (msisdn, claim_date, claimed_at, coins_gained, last_balance)
                             VALUES (?, ?, ?, ?, ?)""",
                          (rec["msisdn"], rec["claim_date"], rec.get("claimed_at"),
                           rec.get("coins_gained", 0), rec.get("last_balance", 0)))
        for al in data.get("expired_session_alerts", []):
            if al.get("user_id") and al.get("msisdn"):
                c.execute("INSERT OR IGNORE INTO expired_session_alerts (user_id, msisdn) VALUES (?, ?)",
                          (al["user_id"], al["msisdn"]))
        for rule in data.get("cached_spin_rules", []):
            if rule.get("msisdn") and rule.get("rule_name"):
                c.execute("""INSERT OR REPLACE INTO cached_spin_rules
                             (msisdn, rule_name, template_id, rule_id, offer_id, org_id,
                              type_code, reward_type, quad_res, last_session_id,
                              last_activity_id, updated_at)
                             VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                          (rule["msisdn"], rule["rule_name"], rule.get("template_id"),
                           rule.get("rule_id"), rule.get("offer_id"), rule.get("org_id"),
                           rule.get("type_code", 2), rule.get("reward_type", 3),
                           rule.get("quad_res", 6), rule.get("last_session_id"),
                           rule.get("last_activity_id"), rule.get("updated_at")))

        problems = _verify_restored_db(c, data)
        if problems:
            conn.rollback()
            conn.close()
            print("[CloudDB] ❌ Restore integrity check FAILED, rolled back: "
                  + "; ".join(problems))
            return False
        conn.commit()
        conn.close()
        print("[CloudDB] Restore integrity check passed "
              f"({sum(_expected_row_counts(data).values())} rows across "
              f"{len(_expected_row_counts(data))} tables).")
        return True

def _do_cloud_push_once():
    global _cloud_backup_failures, _cloud_backup_last_success
    with db_lock:
        conn = get_db()
        c = conn.cursor()
        c.execute("SELECT * FROM users")
        all_users = [dict(r) for r in c.fetchall()]
        c.execute("SELECT * FROM sim_accounts")
        all_sims = [dict(r) for r in c.fetchall()]
        c.execute("SELECT * FROM bot_settings")
        all_settings = {r[0]: r[1] for r in c.fetchall()}
        c.execute("SELECT * FROM access_whitelist")
        all_whitelist = [dict(r) for r in c.fetchall()]
        c.execute("SELECT * FROM required_channels")
        all_channels = [dict(r) for r in c.fetchall()]
        c.execute("SELECT * FROM daily_claim_records")
        all_claim_records = [dict(r) for r in c.fetchall()]
        c.execute("SELECT * FROM expired_session_alerts")
        all_expired_alerts = [dict(r) for r in c.fetchall()]
        c.execute("SELECT * FROM cached_spin_rules")
        all_spin_rules = [dict(r) for r in c.fetchall()]
        conn.close()

    payload_data = {
        "version": "2.4.0",
        "updated_at": datetime.now(BST).strftime("%Y-%m-%d %I:%M:%S %p BST"),
        "snapshot_tables": list(SNAPSHOT_TABLES),
        "users": {str(u["user_id"]): u for u in all_users},
        "sim_accounts": all_sims,
        "bot_settings": all_settings,
        "access_whitelist": all_whitelist,
        "required_channels": all_channels,
        "daily_claim_records": all_claim_records,
        "expired_session_alerts": all_expired_alerts,
        "cached_spin_rules": all_spin_rules
    }
    payload_data["row_counts"] = _expected_row_counts(payload_data)
    payload_data["checksum_sha256"] = _snapshot_checksum(payload_data)
    json_str = json.dumps(payload_data, indent=2, ensure_ascii=False)

    try:
        _atomic_write_text(BACKUP_FILE, json_str)
    except Exception as e:
        _cloud_backup_failures += 1
        print(f"[CloudDB] ❌ Local snapshot write FAILED "
              f"(consecutive_failures={_cloud_backup_failures}): {e}")
        return False

    if not GITHUB_TOKEN:
        _cloud_backup_failures = 0
        _cloud_backup_last_success = payload_data["updated_at"]
        print("[CloudDB] Local snapshot saved (no GITHUB_TOKEN - cloud backup off, "
              "sessions survive only on the Railway Volume).")
        return True
    gist_id = resolve_gist_id(create=True)
    if not gist_id:
        _cloud_backup_failures += 1
        print(f"[CloudDB] ❌ Backup FAILED (consecutive_failures={_cloud_backup_failures}): "
              "no backup Gist available - snapshot kept only in local backup file.")
        return False
    body = {
        "description": GIST_DESCRIPTION,
        "files": {
            "ryze_cloud_db.json": {
                "content": json_str
            }
        }
    }
    url = f"https://api.github.com/gists/{gist_id}"
    r = requests.patch(url, json=body, headers=_gist_headers(), timeout=12)
    if r.status_code == 200:
        _cloud_backup_failures = 0
        _cloud_backup_last_success = payload_data["updated_at"]
        print(f"[CloudDB] ✅ Successfully pushed database to GitHub Gist "
              f"({sum(payload_data['row_counts'].values())} rows, "
              f"{len(SNAPSHOT_TABLES)} tables).")
        return True
    _cloud_backup_failures += 1
    print(f"[CloudDB] ❌ Backup FAILED (consecutive_failures={_cloud_backup_failures}): "
          f"GitHub Gist push returned HTTP {r.status_code}. "
          f"Last successful backup: {_cloud_backup_last_success or 'never'}.")
    return False

def cloud_push_database_worker():
    """Exports SQLite DB to Cloud Gist in background thread, coalescing concurrent writes."""
    global cloud_push_running, cloud_push_pending
    with cloud_push_state_lock:
        cloud_push_pending = True
        if cloud_push_running:
            return
        cloud_push_running = True

    try:
        while True:
            with cloud_push_state_lock:
                if not cloud_push_pending:
                    cloud_push_running = False
                    return
                cloud_push_pending = False
            try:
                _do_cloud_push_once()
            except Exception as e:
                print("[CloudDB] Cloud push failed:", e)
    except Exception as e:
        with cloud_push_state_lock:
            cloud_push_running = False
        print("[CloudDB] Cloud push worker error:", e)

def trigger_cloud_backup_async():
    """Fire-and-forget background snapshot (local file always, Gist when
    GITHUB_TOKEN is configured)."""
    threading.Thread(target=cloud_push_database_worker, daemon=True).start()

def _periodic_cloud_backup_worker(interval=None, max_runs=None):
    """Safety-net backup on a timer, so the snapshot is never older than
    CLOUD_BACKUP_INTERVAL_SECONDS even if a change path forgets to trigger
    one. Failures are logged by _do_cloud_push_once with a consecutive
    failure count; the loop itself never dies."""
    interval = CLOUD_BACKUP_INTERVAL_SECONDS if interval is None else interval
    runs = 0
    while max_runs is None or runs < max_runs:
        time.sleep(interval)
        runs += 1
        try:
            trigger_cloud_backup_async()
        except Exception as e:
            print(f"[CloudDB] ❌ Periodic backup trigger failed: {e}.")

def start_periodic_cloud_backup():
    global _periodic_backup_started
    if _periodic_backup_started:
        return None
    _periodic_backup_started = True
    thread = threading.Thread(target=_periodic_cloud_backup_worker, daemon=True)
    thread.start()
    print(f"[CloudDB] Periodic backup every {CLOUD_BACKUP_INTERVAL_SECONDS}s "
          f"(cloud={'on' if GITHUB_TOKEN else 'off - local snapshot only'}).")
    return thread

init_db()
cloud_pull_database()

def get_user(user_id):
    with db_lock:
        conn = get_db()
        c = conn.cursor()
        c.execute(f"SELECT {_USER_SELECT_COLS} FROM users WHERE user_id = ?", (user_id,))
        row = c.fetchone()
        conn.close()
    if row:
        return _row_to_user_dict(row, persist_device_id=True)
    return None

def get_all_logged_in_users():
    with db_lock:
        conn = get_db()
        c = conn.cursor()
        c.execute(f"""
            SELECT {_USER_SELECT_COLS}
            FROM users
            WHERE access_token IS NOT NULL
              AND COALESCE(session_status, 'active') = 'active'
              AND COALESCE(auto_claim, 1) != 0
        """)
        rows = c.fetchall()
        conn.close()
    return [_row_to_user_dict(row) for row in rows]

def save_user(user_id, **kwargs):
    with db_lock:
        u = get_user(user_id) or {
            "user_id": user_id,
            "msisdn": None,
            "otp_token": None,
            "access_token": None,
            "refresh_token": None,
            "expires_at": None,
            "device_id": str(uuid.uuid4()),
            "state": None,
            "auto_claim": 1,
            "last_auto_claim": None,
            "claim_times": "00:00,12:00",
            "streak_days": 0,
            "total_claimed": 0,
            "last_claim_date": None,
            "first_name": None,
            "username": None,
            "last_claim_coins": 0,
            "current_coins": 0,
            "login_date": None,
            "session_status": "logged_out",
            "custom_claim_amount": MIN_CUSTOM_CLAIM
        }
        for k, v in kwargs.items():
            u[k] = v

        if "session_status" not in kwargs:
            if "access_token" in kwargs:
                u["session_status"] = "active" if kwargs["access_token"] else "logged_out"
            elif not u.get("session_status"):
                u["session_status"] = "active" if u.get("access_token") else "logged_out"

        conn = get_db()
        c = conn.cursor()
        c.execute("""
            INSERT OR REPLACE INTO users (
                user_id, msisdn, otp_token, access_token, refresh_token, expires_at,
                device_id, state, auto_claim, last_auto_claim, claim_times,
                streak_days, total_claimed, last_claim_date,
                first_name, username, last_claim_coins, current_coins, login_date, session_status, custom_claim_amount
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            u["user_id"], u["msisdn"], u["otp_token"], u["access_token"], u["refresh_token"], u["expires_at"],
            u["device_id"], u["state"], u.get("auto_claim", 1), u.get("last_auto_claim"), u.get("claim_times", "00:00,12:00"),
            u.get("streak_days", 0), u.get("total_claimed", 0), u.get("last_claim_date"),
            u.get("first_name"), u.get("username"), u.get("last_claim_coins", 0), u.get("current_coins", 0),
            u.get("login_date"), u.get("session_status", "logged_out"), u.get("custom_claim_amount", MIN_CUSTOM_CLAIM)
        ))
        conn.commit()
        conn.close()
        save_backup_user(user_id, u)
    trigger_cloud_backup_async()

def update_user_streak(user_id, coins_gained, msisdn=None, current_coins=None, last_auto_claim=None):
    with db_lock:
        u = get_user(user_id)
        if not u:
            return 0, 0
        today_str = datetime.now(BST).strftime("%Y-%m-%d")
        last_date = u.get("last_claim_date")
        current_streak = u.get("streak_days") or 0

        if last_date == today_str:
            new_streak = max(current_streak, 1)
        elif last_date:
            yesterday_str = (datetime.now(BST) - timedelta(days=1)).strftime("%Y-%m-%d")
            if last_date == yesterday_str:
                new_streak = current_streak + 1
            else:
                new_streak = 1
        else:
            new_streak = 1

        gained_val = int(coins_gained or 0)
        new_total = (u.get("total_claimed") or 0) + gained_val

        save_kwargs = {
            "streak_days": new_streak,
            "last_claim_date": today_str,
            "total_claimed": new_total,
            "last_claim_coins": gained_val
        }
        if last_auto_claim is not None:
            save_kwargs["last_auto_claim"] = last_auto_claim
        target_msisdn = msisdn or u.get("msisdn")
        # Only update users.current_coins when this SIM is the active SIM on users
        if current_coins is not None and (not target_msisdn or u.get("msisdn") in (None, target_msisdn)):
            save_kwargs["current_coins"] = int(current_coins)
        save_user(user_id, **save_kwargs)

        if target_msisdn:
            conn = get_db()
            c = conn.cursor()
            c.execute(
                "SELECT streak_days, last_claim_date, total_claimed FROM sim_accounts WHERE user_id = ? AND msisdn = ?",
                (user_id, target_msisdn)
            )
            s_row = c.fetchone()
            if s_row:
                s_streak = s_row[0] or 0
                s_last = s_row[1]
                if s_last == today_str:
                    s_new_streak = max(s_streak, 1)
                elif s_last == (datetime.now(BST) - timedelta(days=1)).strftime("%Y-%m-%d"):
                    s_new_streak = s_streak + 1
                else:
                    s_new_streak = 1
                s_new_total = (s_row[2] or 0) + gained_val
                c.execute("""
                    UPDATE sim_accounts SET
                        streak_days = ?,
                        last_claim_date = ?,
                        total_claimed = ?,
                        last_claim_coins = ?,
                        current_coins = COALESCE(?, current_coins),
                        last_auto_claim = COALESCE(?, last_auto_claim)
                    WHERE user_id = ? AND msisdn = ?
                """, (
                    s_new_streak, today_str, s_new_total, gained_val,
                    int(current_coins) if current_coins is not None else None,
                    last_auto_claim, user_id, target_msisdn
                ))
                conn.commit()
            conn.close()
        if target_msisdn:
            bal_val = int(current_coins) if current_coins is not None else int(u.get("current_coins") or 0)
            mark_msisdn_claimed_today(target_msisdn, coins_gained=gained_val, last_balance=bal_val)
    return new_streak, new_total

def get_daily_claim_record(msisdn):
    """Returns today's (BST) claim record dict for a normalized MSISDN if already claimed, else None."""
    norm = normalize_msisdn(msisdn)
    if not norm:
        return None
    today_str = datetime.now(BST).strftime("%Y-%m-%d")
    with db_lock:
        conn = get_db()
        c = conn.cursor()
        c.execute(
            "SELECT msisdn, claim_date, claimed_at, coins_gained, last_balance FROM daily_claim_records WHERE msisdn = ? AND claim_date = ?",
            (norm, today_str)
        )
        row = c.fetchone()
        conn.close()
    if not row:
        return None
    return {
        "msisdn": row[0],
        "claim_date": row[1],
        "claimed_at": row[2],
        "coins_gained": row[3] or 0,
        "last_balance": row[4] or 0,
    }

def mark_msisdn_claimed_today(msisdn, coins_gained=0, last_balance=0):
    """Records that the normalized MSISDN has completed today's (BST) claim."""
    norm = normalize_msisdn(msisdn)
    if not norm:
        return
    now_bst = datetime.now(BST)
    today_str = now_bst.strftime("%Y-%m-%d")
    claimed_at = now_bst.strftime("%I:%M %p, %d %b %Y BST")
    with db_lock:
        conn = get_db()
        c = conn.cursor()
        c.execute("""
            INSERT INTO daily_claim_records (msisdn, claim_date, claimed_at, coins_gained, last_balance)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(msisdn) DO UPDATE SET
                claim_date = excluded.claim_date,
                claimed_at = excluded.claimed_at,
                coins_gained = CASE
                    WHEN daily_claim_records.claim_date = excluded.claim_date
                    THEN daily_claim_records.coins_gained + excluded.coins_gained
                    ELSE excluded.coins_gained
                END,
                last_balance = excluded.last_balance
        """, (norm, today_str, claimed_at, int(coins_gained or 0), int(last_balance or 0)))
        conn.commit()
        conn.close()

def _build_already_claimed_reply(user, record):
    streak_days = (user or {}).get("streak_days") or 0
    total_claimed = (user or {}).get("total_claimed") or 0
    bal = (record or {}).get("last_balance") or (user or {}).get("current_coins") or 0
    claimed_at = (record or {}).get("claimed_at") or "Today"
    gained = (record or {}).get("coins_gained") or 0
    phone = (user or {}).get("msisdn") or (record or {}).get("msisdn") or "N/A"
    markup = InlineKeyboardMarkup()
    markup.row(
        InlineKeyboardButton("📊 Balance & Usage", callback_data="my_balance", style="primary"),
        InlineKeyboardButton("⚡ Exchange MB Store", callback_data="coins_buy_menu", style="primary")
    )
    markup.row(
        InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu", style="primary"),
        InlineKeyboardButton("❌ Close", callback_data="close_message", style="danger")
    )
    reply = (
        "✅ <b>Already Claimed Today</b>\n\n"
        f"<blockquote>"
        f"📱 <b>SIM:</b> <code>{phone}</code>\n"
        f"🕒 <b>Claimed At:</b> <code>{claimed_at}</code>\n"
        f"🔥 <b>Current Streak:</b> <b>{streak_days} Days</b>\n"
        f"🎉 <b>Earned Today:</b> <code>+{gained:,} Coins</code>\n"
        f"💰 <b>Last Balance:</b> <code>{bal:,} Coins</code>\n"
        f"🏆 <b>Bot Lifetime:</b> <code>{total_claimed:,} Coins</code>"
        f"</blockquote>\n"
        "<i>No request was sent. Come back tomorrow after 12:00 AM BST!</i>"
    )
    return reply, markup

# ================= ADMIN REPORTING & ALERTS =================
def send_admin_alert(text, reply_markup=None):
    """Sends notification card to Admin."""
    if not ADMIN_ID:
        return
    if get_setting("admin_alerts_enabled", "1") != "1":
        return
    try:
        bot.send_message(ADMIN_ID, text, reply_markup=reply_markup, parse_mode="HTML")
    except Exception as e:
        print(f"[!] Admin notification failed for ID {ADMIN_ID}:", e)

def notify_admin_login(user, tg_user=None, coins_now=0, data_str="N/A", voice_bal=0):
    """Sends instant report to admin when any user connects their account."""
    try:
        uid = user.get("user_id") if isinstance(user, dict) else user
        if not uid or uid == ADMIN_ID:
            return
        first_name = (tg_user.first_name if tg_user and tg_user.first_name else None) or (user.get("first_name") if isinstance(user, dict) else "User")
        uname = f"@{tg_user.username}" if tg_user and tg_user.username else (f"@{user.get('username')}" if isinstance(user, dict) and user.get("username") else "No @")
        phone = user.get("msisdn", "N/A") if isinstance(user, dict) else "N/A"
        now_str = datetime.now(BST).strftime("%I:%M %p | %d %b %Y BST")
        claim_time = get_setting("auto_claim_time", "12:05")
        
        card = (
            "🔐 <b>USER LOGIN ALERT (Ryze)</b>\n"
            "❖━━━━━━━━━━━━━━━━━━━━❖\n"
            f"👤 <b>Subscriber:</b> <b>{first_name}</b> ({uname})\n"
            f"🆔 <b>Telegram ID:</b> <code>{uid}</code>\n"
            f"📱 <b>Connected SIM:</b> <code>{phone}</code>\n"
            f"🪙 <b>Ryze Coins:</b> <code>{coins_now:,} Coins</code>\n"
            f"🌐 <b>Data:</b> <code>{data_str}</code> | 📞 <b>Minutes:</b> <code>{voice_bal} Mins</code>\n"
            f"⏰ <b>Auto-Claim:</b> Active <i>({claim_time} BST daily)</i>\n"
            f"🕒 <b>Login Time:</b> <code>{now_str}</code>\n"
            "❖━━━━━━━━━━━━━━━━━━━━❖"
        )
        send_admin_alert(card)
    except Exception as e:
        print("[!] notify_admin_login error:", e)

def notify_admin_logout(user, tg_user=None, action="Disconnected Active SIM", msisdn=None):
    """Sends real-time logout alert to ADMIN_ID when a subscriber disconnects a Ryze SIM."""
    try:
        uid = user.get("user_id") if isinstance(user, dict) else user
        if not uid or uid == ADMIN_ID:
            return
        first_name = (tg_user.first_name if tg_user and tg_user.first_name else None) or (user.get("first_name") if isinstance(user, dict) else "User")
        uname = f"@{tg_user.username}" if tg_user and tg_user.username else (f"@{user.get('username')}" if isinstance(user, dict) and user.get("username") else "No @")
        phone = msisdn or (user.get("msisdn") if isinstance(user, dict) else "N/A")
        now_str = datetime.now(BST).strftime("%I:%M %p | %d %b %Y BST")
        
        card = (
            "🚪 <b>USER LOGOUT ALERT (Ryze)</b>\n"
            "❖━━━━━━━━━━━━━━━━━━━━❖\n"
            f"👤 <b>Subscriber:</b> <b>{first_name}</b> ({uname})\n"
            f"🆔 <b>Telegram ID:</b> <code>{uid}</code>\n"
            f"📱 <b>Disconnected SIM:</b> <code>{phone}</code>\n"
            f"ℹ️ <b>Action:</b> <i>{action}</i>\n"
            f"🕒 <b>Logout Time:</b> <code>{now_str}</code>\n"
            "❖━━━━━━━━━━━━━━━━━━━━❖"
        )
        send_admin_alert(card)
    except Exception as e:
        print("[!] notify_admin_logout error:", e)

def notify_admin_claim(user, trigger_type, coins_gained, total_coins, streak_days, tg_user=None):
    """Sends instant report to admin whenever any user claims coins."""
    try:
        uid = user.get("user_id") if isinstance(user, dict) else user
        if not uid or uid == ADMIN_ID:
            return
        fresh_user = get_user(uid)
        first_name = (tg_user.first_name if tg_user and tg_user.first_name else None) or ((fresh_user or {}).get("first_name")) or (user.get("first_name") if isinstance(user, dict) else "User")
        uname_raw = (tg_user.username if tg_user and tg_user.username else None) or ((fresh_user or {}).get("username")) or (user.get("username") if isinstance(user, dict) else None)
        uname = f"@{uname_raw}" if uname_raw else "No @"
        phone = (user.get("msisdn") if isinstance(user, dict) and user.get("msisdn") else None) or ((fresh_user or {}).get("msisdn")) or "N/A"
        total_claimed = (
            (fresh_user.get("total_claimed") if fresh_user else None)
            or (user.get("total_claimed", 0) if isinstance(user, dict) else 0)
            or 0
        )
        now_str = datetime.now(BST).strftime("%I:%M %p | %d %b %Y BST")
        
        gain_str = f"+{coins_gained:,} Coins" if coins_gained > 0 else "0 Coins (Already collected today)"
        card = (
            "🪙 <b>COIN CLAIM ALERT (Ryze)</b>\n"
            "❖━━━━━━━━━━━━━━━━━━━━❖\n"
            f"👤 <b>Subscriber:</b> <b>{first_name}</b> ({uname})\n"
            f"🆔 <b>Telegram ID:</b> <code>{uid}</code>\n"
            f"📱 <b>SIM:</b> <code>{phone}</code>\n"
            f"⚡ <b>Action:</b> {trigger_type}\n"
            f"🎉 <b>Collected:</b> <code>{gain_str}</code>\n"
            f"💰 <b>Total Balance:</b> <code>{total_coins:,} Coins</code>\n"
            f"🏆 <b>Bot Lifetime:</b> <code>{total_claimed:,} Coins</code>\n"
            f"🔥 <b>Streak:</b> <b>{streak_days} Days</b>\n"
            f"🕒 <b>Time:</b> <code>{now_str}</code>\n"
            "❖━━━━━━━━━━━━━━━━━━━━❖"
        )
        send_admin_alert(card)
    except Exception as e:
        print("[!] notify_admin_claim error:", e)

# ================= ADMIN ENTERPRISE DASHBOARD & MENUS =================
def render_admin_dashboard(chat_id, message_id=None):
    users = get_all_users()
    total_users = len(users)
    logged_in = [u for u in users if u.get("access_token")]
    auto_active = [u for u in logged_in if u.get("auto_claim", 1)]
    unauth = [u for u in users if not u.get("access_token")]

    auth_rate = (len(logged_in) / total_users * 100.0) if total_users > 0 else 0.0
    auto_rate = (len(auto_active) / len(logged_in) * 100.0) if len(logged_in) > 0 else 0.0

    mode = get_setting("bot_access_mode", "public")
    alerts_enabled = get_setting("admin_alerts_enabled", "1") == "1"
    auto_time = get_setting("auto_claim_time", "12:05")
    whitelisted = get_all_whitelisted()
    max_sims = get_max_sim_limit()
    sim_limit_text = f"{max_sims} SIMs Max" if max_sims > 0 else "Unlimited ♾️"
    sim_btn_label = f"{max_sims} SIMs" if max_sims > 0 else "Unlimited"
    max_claim_lim = get_max_custom_claim_limit()
    max_claim_short = format_coin_short(max_claim_lim)
    pause_msg = get_setting("pause_custom_message", "Service Paused")
    pause_clean = " ".join(pause_msg.split())
    pause_preview = (pause_clean[:45] + "...") if len(pause_clean) > 45 else pause_clean

    fleet_coins, total_harvested = compute_fleet_totals(users)

    is_paused = (mode == "paused")
    mode_badge = "⏸️ Paused (Restricted)" if is_paused else "🟢 Public (Everyone)"
    alerts_badge = "🔔 Live Alerts Active" if alerts_enabled else "🔕 Muted (Quiet Mode)"
    now_bst_str = datetime.now(BST).strftime("%I:%M %p | %d %b %Y BST")

    text = (
        f"👑 <b>𝐏𝐑𝐈𝐌𝐄 𝐀𝐃𝐌𝐈𝐍 𝐂𝐎𝐌𝐌𝐀𝐍𝐃 𝐂𝐄𝐍𝐓𝐄𝐑</b> 👑\n"
        f"❖━━━━━━━━━━━━━━━━━━━━❖\n"
        f"<blockquote>"
        f"🌐 <b>Gateway:</b> <code>ONLINE (Render 24/7)</code>\n"
        f"🛡️ <b>Access Mode:</b> <b>{mode_badge}</b>\n"
        f"🔔 <b>Admin Alerts:</b> <b>{alerts_badge}</b>\n"
        f"🕒 <b>Server BST:</b> <code>{now_bst_str}</code>"
        f"</blockquote>\n\n"
        f"📊 <b>Audience Telemetry:</b>\n"
        f"• Total Registered: <b>{total_users} Subscribers</b>\n"
        f"• Connected Sessions: <b>{len(logged_in)} Accounts ({auth_rate:.1f}%)</b>\n"
        f"• 24/7 Auto-Claim: <b>{len(auto_active)} Users ({auto_rate:.1f}%)</b>\n"
        f"• Logged Out / Unlinked: <b>{len(unauth)} Users</b>\n"
        f"• Whitelist Members: <b>{len(whitelisted)} VIPs</b>\n"
        f"• SIM Limit / User: <b>{sim_limit_text}</b>\n"
        f"• Max Custom Claim: <b>{max_claim_short} ({max_claim_lim:,} Coins)</b>\n"
        f"• Total Fleet Balance: <b>{fleet_coins:,} Coins</b>\n"
        f"• Lifetime Harvested: <b>{total_harvested:,} Coins</b>\n\n"
        f"⚙️ <b>Automation Pipeline:</b>\n"
        f"• Daily Schedule: <code>{auto_time} BST (Daily)</code>\n"
        f"• Target Protocols: <code>150K Jackpot Wheel & Streaks</code>\n"
        f"• Cloud Persistence: <code>Remote GitHub Gist (100% Safe)</code>\n\n"
        f"📝 <b>Live Pause Notice Preview:</b>\n"
        f"<blockquote><i>\"{pause_preview}\"</i></blockquote>\n"
        f"❖━━━━━━━━━━━━━━━━━━━━❖\n"
        f"<i>Select an action below to manage system settings or trigger operations:</i>"
    )

    markup = InlineKeyboardMarkup()
    pause_btn_text = "▶️ Resume Bot" if is_paused else "⏸️ Pause Bot"
    pause_style = "success" if is_paused else "danger"
    markup.row(
        InlineKeyboardButton(pause_btn_text, callback_data="admin_toggle_pause", style=pause_style),
        InlineKeyboardButton(f"🕒 Time: {auto_time} BST", callback_data="admin_claim_time_menu", style="primary")
    )
    alert_btn_text = "🔔 Alerts: ON" if alerts_enabled else "🔕 Alerts: MUTED"
    alert_style = "success" if alerts_enabled else "danger"
    markup.row(
        InlineKeyboardButton(f"👥 Whitelist ({len(whitelisted)})", callback_data="admin_whitelist_menu", style="primary"),
        InlineKeyboardButton(f"📱 SIM Limit ({sim_btn_label})", callback_data="admin_set_sim_limit_menu", style="primary")
    )
    markup.row(
        InlineKeyboardButton(alert_btn_text, callback_data="admin_toggle_alerts", style=alert_style),
        InlineKeyboardButton("📢 Broadcast", callback_data="admin_prompt_broadcast", style="primary")
    )
    rep_cnt = get_rewardwon_replay_count()
    d_lock = "ON" if is_daily_lock_enabled() else "OFF"
    markup.row(
        InlineKeyboardButton(f"🎯 User Max ({max_claim_short})", callback_data="admin_claim_limit_menu", style="success"),
        InlineKeyboardButton(f"🔁 Replay ({rep_cnt}x) | Lock:{d_lock}", callback_data="admin_replay_menu", style="primary")
    )
    ch_count = len(get_required_channels())
    gate_badge = "ON" if is_channel_gate_enabled() else "OFF"
    markup.row(
        InlineKeyboardButton(f"📢 Channels ({ch_count} | {gate_badge})", callback_data="admin_channels_menu", style="primary"),
        InlineKeyboardButton("🎨 Branding & UI", callback_data="admin_branding_menu", style="primary")
    )
    markup.row(
        InlineKeyboardButton("⚡ Claim All Accounts", callback_data="admin_claim_all_users", style="success"),
        InlineKeyboardButton("📝 Pause Notice", callback_data="admin_prompt_pause_msg", style="primary")
    )
    markup.row(
        InlineKeyboardButton("📊 Users & Stats", callback_data="admin_telemetry_page_0", style="primary"),
        InlineKeyboardButton("📥 Backup DB", callback_data="admin_export_db", style="primary")
    )
    markup.row(
        InlineKeyboardButton("🔄 Refresh Hub", callback_data="admin_refresh_report", style="primary"),
        InlineKeyboardButton("🏠 User View", callback_data="main_menu", style="danger")
    )

    if message_id:
        try:
            bot.edit_message_text(text, chat_id, message_id, reply_markup=markup)
            return
        except Exception:
            pass
    bot.send_message(chat_id, text, reply_markup=markup)

def render_channel_manager_menu(chat_id, message_id=None):
    channels = get_required_channels()
    gate_on = is_channel_gate_enabled()
    gate_txt = "🟢 ACTIVE (Users must join)" if gate_on else "🔴 DISABLED (Open Access)"
    lines = []
    for idx, ch in enumerate(channels, start=1):
        lines.append(f"  {idx}. <b>{ch.get('title') or ch['chat_id']}</b> — <code>{ch['chat_id']}</code>")
    ch_list = "\n".join(lines) if lines else "  <i>No channels configured.</i>"
    text = (
        f"╭━〔 📢 <b>𝐂𝐇𝐀𝐍𝐍𝐄𝐋 𝐆𝐀𝐓𝐄 𝐌𝐀𝐍𝐀𝐆𝐄𝐑</b> 〕━╮\n"
        f"{BRAND_DIVIDER}\n"
        f"<blockquote>"
        f"◈ <b>Join Gate Status:</b> {gate_txt}\n"
        f"◈ <b>Required Channels ({len(channels)}):</b>\n{ch_list}\n\n"
        f"<i>Tip: Make sure the bot is Admin in every channel listed above.</i>"
        f"</blockquote>"
    )
    markup = InlineKeyboardMarkup()
    toggle_lbl = "🔴 Turn Join Gate OFF" if gate_on else "🟢 Turn Join Gate ON"
    markup.row(InlineKeyboardButton(toggle_lbl, callback_data="admin_ch_toggle_gate"))
    markup.row(
        InlineKeyboardButton("➕ Add Channel", callback_data="admin_ch_add"),
        InlineKeyboardButton("➖ Remove Channel", callback_data="admin_ch_remove")
    )
    markup.row(InlineKeyboardButton("🔙 Back to Admin Center", callback_data="admin_hub"))
    if message_id:
        try:
            bot.edit_message_text(text, chat_id, message_id, reply_markup=markup)
            return
        except Exception:
            pass
    bot.send_message(chat_id, text, reply_markup=markup)

def render_branding_menu(chat_id, message_id=None):
    text = (
        f"╭━〔 🎨 <b>𝐁𝐑𝐀𝐍𝐃𝐈𝐍𝐆 & 𝐔𝐈 𝐂𝐔𝐒𝐓𝐎𝐌𝐈𝐙𝐄𝐑</b> 〕━╮\n"
        f"{BRAND_DIVIDER}\n"
        f"<blockquote>"
        f"◈ <b>Bot Title:</b> <code>{get_brand_name()}</code>\n"
        f"◈ <b>Tagline:</b> <i>{get_welcome_tagline()}</i>\n"
        f"◈ <b>Channel / Support URL:</b> <code>{get_support_url()}</code>\n\n"
        f"<i>Customize everything live without editing code!</i>"
        f"</blockquote>"
    )
    markup = InlineKeyboardMarkup()
    markup.row(InlineKeyboardButton("✏️ Edit Bot Title", callback_data="admin_edit_brand_name"))
    markup.row(InlineKeyboardButton("✨ Edit Welcome Tagline", callback_data="admin_edit_tagline"))
    markup.row(InlineKeyboardButton("🔗 Edit Channel/Support URL", callback_data="admin_edit_support_url"))
    markup.row(InlineKeyboardButton("🔙 Back to Admin Center", callback_data="admin_hub"))
    if message_id:
        try:
            bot.edit_message_text(text, chat_id, message_id, reply_markup=markup)
            return
        except Exception:
            pass
    bot.send_message(chat_id, text, reply_markup=markup)

def render_admin_claim_limit_menu(chat_id, message_id=None):
    cur = get_max_custom_claim_limit()
    text = (
        f"🎯 <b>Configure Max Custom Claim Limit</b>\n"
        f"❖━━━━━━━━━━━━━━━━━━━━❖\n"
        f"<blockquote>"
        f"⚙️ <b>Current Max Limit:</b> <code>{format_coin_short(cur)} ({cur:,} Coins/day)</code>\n\n"
        f"Controls the maximum daily custom coin claim limit users can set (up to <b>5B / 5,000,000,000</b>)."
        f"</blockquote>\n\n"
        f"<i>Select a preset below or choose custom to type:</i>"
    )
    markup = InlineKeyboardMarkup()
    markup.row(
        InlineKeyboardButton("1.5M", callback_data="admin_set_claim_lim_1500000"),
        InlineKeyboardButton("10M", callback_data="admin_set_claim_lim_10000000"),
        InlineKeyboardButton("50M", callback_data="admin_set_claim_lim_50000000")
    )
    markup.row(
        InlineKeyboardButton("500M", callback_data="admin_set_claim_lim_500000000"),
        InlineKeyboardButton("1B", callback_data="admin_set_claim_lim_1000000000"),
        InlineKeyboardButton("5B (Max)", callback_data="admin_set_claim_lim_5000000000")
    )
    markup.row(
        InlineKeyboardButton("✍️ Custom Value (up to 5B)", callback_data="admin_set_claim_lim_custom")
    )
    markup.row(InlineKeyboardButton("🔙 Back to Admin Hub", callback_data="admin_hub"))
    if message_id:
        try:
            bot.edit_message_text(text, chat_id, message_id, reply_markup=markup)
            return
        except Exception:
            pass
    bot.send_message(chat_id, text, reply_markup=markup)

def render_admin_replay_menu(chat_id, message_id=None):
    rep = get_rewardwon_replay_count()
    lock_on = is_daily_lock_enabled()
    lock_txt = "🔴 ON (Blocks 2nd claim/day)" if lock_on else "🟢 OFF (Unlimited claims/day)"
    text = (
        f"╭━〔 🔁 <b>𝐑𝐄𝐏𝐋𝐀𝐘 & 𝐂𝐋𝐀𝐈𝐌 𝐄𝐍𝐆𝐈𝐍𝐄</b> 〕━╮\n"
        f"{BRAND_DIVIDER}\n"
        f"<blockquote>"
        f"◈ <b>Daily Local Lock:</b> {lock_txt}\n"
        f"◈ <b>RewardWon Replay Count:</b> <code>{rep}x per spin rule</code>\n\n"
        f"<i>When Daily Lock is OFF, users can press Claim anytime and requests go straight to Gamize servers.</i>"
        f"</blockquote>"
    )
    markup = InlineKeyboardMarkup()
    lock_btn = "🟢 Turn Daily Lock OFF (Unlimited)" if lock_on else "🔴 Turn Daily Lock ON (1/day)"
    lock_style = "success" if lock_on else "danger"
    markup.row(InlineKeyboardButton(lock_btn, callback_data="admin_toggle_daily_lock", style=lock_style))
    markup.row(
        InlineKeyboardButton("1x", callback_data="admin_set_replay_1", style="success" if rep == 1 else "primary"),
        InlineKeyboardButton("2x", callback_data="admin_set_replay_2", style="success" if rep == 2 else "primary"),
        InlineKeyboardButton("3x", callback_data="admin_set_replay_3", style="success" if rep == 3 else "primary"),
        InlineKeyboardButton("5x", callback_data="admin_set_replay_5", style="success" if rep == 5 else "primary")
    )
    markup.row(InlineKeyboardButton("🔙 Back to Admin Center", callback_data="admin_hub", style="danger"))
    if message_id:
        try:
            bot.edit_message_text(text, chat_id, message_id, reply_markup=markup)
            return
        except Exception:
            pass
    bot.send_message(chat_id, text, reply_markup=markup)

def render_sim_limit_menu(chat_id, message_id=None):
    cur = get_max_sim_limit()
    disp = f"{cur} SIMs Max" if cur > 0 else "Unlimited ♾️"
    text = (
        f"📱 <b>Configure User SIM Capacity Limit</b>\n"
        f"❖━━━━━━━━━━━━━━━━━━━━❖\n"
        f"<blockquote>"
        f"⚙️ <b>Current Capacity:</b> <code>{disp}</code>\n\n"
        f"Controls how many Banglalink Ryze SIM cards each regular user is permitted to link and auto-claim in the bot."
        f"</blockquote>\n\n"
        f"<i>Select a preset below or choose custom to type:</i>"
    )
    markup = InlineKeyboardMarkup()
    markup.row(
        InlineKeyboardButton("1 SIM", callback_data="set_sim_lim_1"),
        InlineKeyboardButton("2 SIMs", callback_data="set_sim_lim_2"),
        InlineKeyboardButton("3 SIMs", callback_data="set_sim_lim_3")
    )
    markup.row(
        InlineKeyboardButton("4 SIMs", callback_data="set_sim_lim_4"),
        InlineKeyboardButton("5 SIMs", callback_data="set_sim_lim_5"),
        InlineKeyboardButton("10 SIMs", callback_data="set_sim_lim_10")
    )
    markup.row(
        InlineKeyboardButton("♾️ Unlimited", callback_data="set_sim_lim_0"),
        InlineKeyboardButton("✍️ Custom Value", callback_data="set_sim_lim_custom")
    )
    markup.row(InlineKeyboardButton("🔙 Back to Admin Hub", callback_data="admin_hub"))
    if message_id:
        try:
            bot.edit_message_text(text, chat_id, message_id, reply_markup=markup)
            return
        except Exception:
            pass
    bot.send_message(chat_id, text, reply_markup=markup)

def render_whitelist_menu(chat_id, message_id=None):
    whitelisted = get_all_whitelisted()
    lines = []
    for idx, w in enumerate(whitelisted, start=1):
        uid = w.get("user_id") or "N/A"
        uname = f"@{w.get('username')}" if w.get("username") else "No @"
        lines.append(f"{idx}. <b>{uname}</b> (<code>{uid}</code>) - <i>Added {w.get('added_at', '')}</i>")

    list_str = "\n".join(lines) if lines else "<i>No whitelisted users yet.</i>"

    text = (
        f"👥 <b>VIP Whitelist Management</b>\n"
        f"❖━━━━━━━━━━━━━━━━━━━━❖\n\n"
        f"Whitelisted accounts bypass pause restrictions and can use the bot 24/7.\n\n"
        f"📋 <b>Current Members ({len(whitelisted)}):</b>\n"
        f"{list_str}\n\n"
        f"❖━━━━━━━━━━━━━━━━━━━━❖\n"
        f"<i>Select an option below:</i>"
    )

    markup = InlineKeyboardMarkup()
    markup.row(
        InlineKeyboardButton("➕ Add VIP User", callback_data="admin_wl_add"),
        InlineKeyboardButton("➖ Remove VIP User", callback_data="admin_wl_remove")
    )
    markup.row(
        InlineKeyboardButton("⬅️ Back to Admin Hub", callback_data="admin_refresh_report")
    )

    if message_id:
        try:
            bot.edit_message_text(text, chat_id, message_id, reply_markup=markup)
            return
        except Exception:
            pass
    bot.send_message(chat_id, text, reply_markup=markup)

def render_claim_time_menu(chat_id, message_id=None):
    cur_time = get_setting("auto_claim_time", "12:05")
    text = (
        f"🕒 <b>Set Daily Auto-Claim Time (BST)</b>\n"
        f"❖━━━━━━━━━━━━━━━━━━━━❖\n\n"
        f"Currently, the daily auto-claim worker runs for all accounts at: <code>{cur_time} BST</code>\n\n"
        f"<i>Select a preset below or type a custom time:</i>"
    )
    markup = InlineKeyboardMarkup()
    markup.row(
        InlineKeyboardButton("☀️ 12:05 BST (Default)", callback_data="admin_set_time_12:05"),
        InlineKeyboardButton("🌙 00:05 BST", callback_data="admin_set_time_00:05")
    )
    markup.row(
        InlineKeyboardButton("🌅 06:00 BST", callback_data="admin_set_time_06:00"),
        InlineKeyboardButton("🌆 18:00 BST", callback_data="admin_set_time_18:00")
    )
    markup.row(
        InlineKeyboardButton("🕒 02:30 BST", callback_data="admin_set_time_02:30"),
        InlineKeyboardButton("✏️ Custom Input", callback_data="admin_set_time_custom")
    )
    markup.row(
        InlineKeyboardButton("⬅️ Back to Admin Hub", callback_data="admin_refresh_report")
    )

    if message_id:
        try:
            bot.edit_message_text(text, chat_id, message_id, reply_markup=markup)
            return
        except Exception:
            pass
    bot.send_message(chat_id, text, reply_markup=markup)

def show_telemetry_view(chat_id, message_id=None, page=0):
    users = get_all_users()
    total = len(users)
    PAGE_SIZE = 5
    total_pages = max(1, (total + PAGE_SIZE - 1) // PAGE_SIZE)
    page = max(0, min(page, total_pages - 1))

    start_idx = page * PAGE_SIZE
    end_idx = min(start_idx + PAGE_SIZE, total)
    page_users = users[start_idx:end_idx]

    lines = []
    for idx, u in enumerate(page_users, start=start_idx + 1):
        uid = u.get("user_id")
        fname = u.get("first_name") or "User"
        uname = f"@{u.get('username')}" if u.get("username") else "No @"
        phone = u.get("msisdn") or "No SIM"
        if u.get("access_token"):
            status = "🟢 Logged In"
        elif u.get("session_status") == "expired":
            status = "🔴 Logged Out (Expired)"
        else:
            status = "🔴 Logged Out"
        coins = u.get("current_coins") or 0
        earned = u.get("total_claimed") or 0
        streak = u.get("streak_days") or 0
        lines.append(
            f"<b>{idx}. {fname}</b> ({uname}) | <code>{uid}</code>\n"
            f"📱 <code>{phone}</code> ({status})\n"
            f"🪙 <b>Balance:</b> <code>{coins:,}</code> | 🏆 <b>Earned:</b> <code>+{earned:,}</code> | 🔥 <b>{streak}d</b>"
        )

    list_str = "\n\n".join(lines) if lines else "<i>No users found.</i>"
    text = (
        f"📊 <b>Subscriber Directory (Page {page+1}/{total_pages})</b>\n"
        f"❖━━━━━━━━━━━━━━━━━━━━❖\n\n"
        f"{list_str}\n\n"
        f"❖━━━━━━━━━━━━━━━━━━━━❖\n"
        f"<i>Total registered users: {total}</i>"
    )

    markup = InlineKeyboardMarkup()
    nav_row = []
    if page > 0:
        nav_row.append(InlineKeyboardButton("⬅️ Prev", callback_data=f"admin_telemetry_page_{page-1}"))
    if page < total_pages - 1:
        nav_row.append(InlineKeyboardButton("Next ➡️", callback_data=f"admin_telemetry_page_{page+1}"))
    if nav_row:
        markup.row(*nav_row)
    markup.row(
        InlineKeyboardButton("⬅️ Back to Admin Hub", callback_data="admin_refresh_report")
    )

    if message_id:
        try:
            bot.edit_message_text(text, chat_id, message_id, reply_markup=markup)
            return
        except Exception:
            pass
    bot.send_message(chat_id, text, reply_markup=markup)

# ================= RYZE API CLIENT =================
BASE_URL = "https://ryzeapi.ryze.live"

# OTP proxies are supplied at runtime via OTP_PROXIES (comma-separated URLs) or OTP_PROXY_URL env var.
DEFAULT_OTP_PROXIES = []
_otp_proxy_lock = threading.Lock()
_otp_proxy_idx = 0

def _get_otp_proxies():
    env_list = os.environ.get("OTP_PROXIES", "").strip()
    if env_list:
        return [p.strip() for p in env_list.split(",") if p.strip()]
    single = os.environ.get("OTP_PROXY_URL", "").strip()
    if single:
        return [single]
    return list(DEFAULT_OTP_PROXIES)

def _post_otp_with_proxy(url, payload, headers, timeout=12):
    global _otp_proxy_idx
    proxy_pool = _get_otp_proxies()
    if not proxy_pool:
        r = requests.post(url, json=payload, headers=headers, timeout=timeout)
        return _parse_json_with_status(r)

    with _otp_proxy_lock:
        start = _otp_proxy_idx % len(proxy_pool)
        _otp_proxy_idx += 1

    ordered = proxy_pool[start:] + proxy_pool[:start]
    last_err = None
    for proxy_url in ordered[:6]:
        proxies = {"http": proxy_url, "https": proxy_url}
        try:
            r = requests.post(url, json=payload, headers=headers, proxies=proxies, timeout=5)
            res = _parse_json_with_status(r)
            # Retry on next proxy if WAF/rate-limit blocked at IP level (403/429 without valid API JSON)
            if r.status_code in (403, 429) and "status" not in res:
                last_err = f"HTTP {r.status_code} via {proxy_url}"
                continue
            return res
        except Exception as e:
            last_err = str(e)
            continue

    # Final fallback: direct request if all proxies failed
    try:
        r = requests.post(url, json=payload, headers=headers, timeout=10)
        return _parse_json_with_status(r)
    except Exception as e:
        return {"status": "error", "message": last_err or str(e)}

def normalize_msisdn(msisdn):
    if not msisdn:
        return ""
    clean = "".join(filter(str.isdigit, str(msisdn)))
    if clean.startswith("880"):
        return clean
    elif clean.startswith("01"):
        return f"88{clean}"
    elif clean.startswith("1") and len(clean) == 10:
        return f"880{clean}"
    return clean

def get_ryze_headers(user=None):
    device_id = user["device_id"] if user and user.get("device_id") else str(uuid.uuid4())
    headers = {
        "User-Agent": "Ryze-release/android/2.20.0",
        "Accept": "application/json",
        "Content-Type": "application/json",
        "Accept-Language": "en",
        "X-Platform-Name": "android",
        "X-Version-Code": "220000",
        "X-Country-Code": "88",
        "X-Device-Id": device_id
    }
    if user and user.get("access_token"):
        headers["Authorization"] = f"Bearer {user['access_token']}"
    if user and user.get("msisdn"):
        full_msisdn = normalize_msisdn(user["msisdn"])
        headers["X-Msisdn"] = full_msisdn
        headers["X-user-id"] = full_msisdn
    return headers

def api_send_otp(user, msisdn):
    url = f"{BASE_URL}/api/v1/auth/send-otp"
    full_msisdn = normalize_msisdn(msisdn)
    payload = {"msisdn": full_msisdn, "country_code": "88"}
    headers = get_ryze_headers(user)
    headers.pop("Authorization", None)
    headers["X-Country-Code"] = "88"
    headers["X-Msisdn"] = full_msisdn
    headers["X-user-id"] = full_msisdn
    return _post_otp_with_proxy(url, payload, headers, timeout=12)

def api_login_otp(user, otp):
    url = f"{BASE_URL}/api/v1/auth/otp-login"
    full_msisdn = normalize_msisdn(user["msisdn"])
    payload = {
        "msisdn": full_msisdn,
        "country_code": "88",
        "otp": str(otp).strip(),
        "otp_token": user["otp_token"]
    }
    headers = get_ryze_headers(user)
    headers.pop("Authorization", None)
    headers["X-Country-Code"] = "88"
    headers["X-Msisdn"] = full_msisdn
    headers["X-user-id"] = full_msisdn
    return _post_otp_with_proxy(url, payload, headers, timeout=12)

def is_auth_error(res):
    if not isinstance(res, dict):
        return False
    if res.get("status_code") in [401, 403]:
        return True
    err = res.get("error")
    if isinstance(err, dict):
        err_code = str(err.get("code", "")).upper()
        if err_code in ["AUTH_1001", "AUTH_1002", "AUTH_1003", "AUTH_1004", "UNAUTHORIZED", "TOKEN_EXPIRED", "INVALID_TOKEN"]:
            return True
    code_val = str(res.get("code", "")).upper()
    if code_val in ["401", "403", "AUTH_1001", "AUTH_1002", "AUTH_1003", "AUTH_1004", "UNAUTHORIZED"]:
        return True
    if res.get("status") in ["failed", "error", "fail"] or res.get("success") is False:
        msg = (str(res.get("message", "")) + " " + str(err or "")).lower()
        auth_keywords = [
            "token invalid", "invalid token", "unauthorized", "unauthenticated",
            "expired", "auth_1001", "auth_1002", "auth_1003", "auth_1004",
            "logged out", "session not found", "invalid session",
            "invalid refresh", "token not found", "revoked", "jwt"
        ]
        if any(kw in msg for kw in auth_keywords):
            return True
    return False

def notify_user_session_expired(user):
    """Safely alerts subscriber when their Ryze session has expired and token refresh failed."""
    if not isinstance(user, dict):
        return
    user_id = user.get("user_id")
    if not user_id:
        return
    msisdn = local_msisdn(user.get("msisdn")) if "local_msisdn" in globals() and user.get("msisdn") else (user.get("msisdn") or "Your SIM")
    reply = (
        "⚠️ <b>Ryze Session Notice</b>\n\n"
        "<blockquote>"
        f"📱 <b>SIM:</b> <code>{msisdn}</code>\n"
        f"📌 <b>Reason:</b> Login session expired or logged out on Banglalink servers.\n"
        f"💰 <b>Security:</b> All previous coins and balance are safe."
        f"</blockquote>\n\n"
        "👉 Please tap below or send /login to reconnect with OTP."
    )
    markup = InlineKeyboardMarkup()
    markup.row(
        InlineKeyboardButton("📱 Login Again", callback_data="start_login", style="primary"),
        InlineKeyboardButton("❌ Close", callback_data="close_message", style="danger")
    )
    try:
        bot.send_message(user_id, reply, reply_markup=markup)
    except Exception as e:
        print(f"[SessionNotice] Could not alert user {user_id}:", e)

def _parse_json_with_status(r):
    try:
        res = r.json()
        if isinstance(res, dict):
            if "status_code" not in res:
                res["status_code"] = r.status_code
            return res
        return {"status_code": r.status_code, "data": res}
    except Exception:
        return {"status_code": r.status_code, "text": r.text}

def api_refresh_token(user, persist=True):
    refresh_tok = user.get("refresh_token")
    if not refresh_tok:
        return {"status": "failed", "status_code": 401, "message": "No refresh token available"}
    url = f"{BASE_URL}/api/v1/auth/token/refresh"
    headers = get_ryze_headers(user)
    # Strip expired authorization header so gateway doesn't reject refresh payload
    headers.pop("Authorization", None)
    payload = {
        "msisdn": normalize_msisdn(user.get("msisdn")),
        "refreshToken": refresh_tok,
        "refresh_token": refresh_tok,
        "isLogoutFromAll": False
    }
    try:
        r = requests.post(url, json=payload, headers=headers, timeout=12)
        res = _parse_json_with_status(r)

        # Fallback: if gateway requires refresh token as Bearer header
        if is_auth_error(res) or r.status_code in [401, 403]:
            headers_fb = dict(headers)
            headers_fb["Authorization"] = f"Bearer {refresh_tok}"
            try:
                r_fb = requests.post(url, json=payload, headers=headers_fb, timeout=12)
                res_fb = _parse_json_with_status(r_fb)
                if res_fb.get("status") == "success" and isinstance(res_fb.get("data"), dict) and res_fb["data"].get("access_token"):
                    res = res_fb
            except Exception:
                pass

        if res.get("status") == "success" and isinstance(res.get("data"), dict):
            d = res["data"]
            new_acc = d.get("access_token")
            if not new_acc:
                return {"status": "failed", "message": "Missing access_token in refresh response"}
            new_ref = d.get("refresh_token") or refresh_tok
            new_exp = d.get("expires_at")
            user_id = user.get("user_id")
            if user_id and persist:
                update_sim_tokens(user_id, user.get("msisdn"), new_acc, new_ref, new_exp)
            user["access_token"] = new_acc
            user["refresh_token"] = new_ref
            user["expires_at"] = new_exp
        return res
    except Exception as e:
        return {"status": "error", "message": str(e)}

def _ryze_request(user, method, url, params=None, json_data=None, timeout=12):
    """
    Automatic Token Refresh Wrapper:
    If any Ryze endpoint fails with session expiration or AUTH_1002,
    it automatically invokes api_refresh_token (with isLogoutFromAll: False),
    updates the local & cloud DB, and retries the request seamlessly.
    If refresh fails due to invalid/expired session, marks the session logged out.
    """
    if user is not None and not user.get("access_token"):
        return {"status": "failed", "status_code": 401, "message": "Not logged in"}
    headers = get_ryze_headers(user) if user else get_ryze_headers()
    try:
        if method.upper() == "GET":
            r = requests.get(url, headers=headers, params=params, timeout=timeout)
        else:
            r = requests.post(url, headers=headers, params=params, json=json_data or {}, timeout=timeout)
        res = _parse_json_with_status(r)

        if is_auth_error(res) and user:
            ref = api_refresh_token(user) if user.get("refresh_token") else None
            if ref and ref.get("status") == "success" and user.get("access_token"):
                headers = get_ryze_headers(user)
                if method.upper() == "GET":
                    r2 = requests.get(url, headers=headers, params=params, timeout=timeout)
                else:
                    r2 = requests.post(url, headers=headers, params=params, json=json_data or {}, timeout=timeout)
                retry_res = _parse_json_with_status(r2)
                if is_auth_error(retry_res):
                    invalidate_expired_session(user, notify_user=True, notify_admin=True)
                return retry_res
            if not user.get("refresh_token") or (ref and is_auth_error(ref)):
                invalidate_expired_session(user, notify_user=True, notify_admin=True)
        return res
    except Exception as e:
        return {"status": "error", "message": str(e)}

def api_get_me(user):
    url = f"{BASE_URL}/api/v1/me"
    return _ryze_request(user, "GET", url)

def api_get_products():
    url = f"{BASE_URL}/api/v1/products"
    return _ryze_request(None, "GET", url)

# ================= COINS & GAMIFICATION APIS =================
def api_get_loyalty_profile(user):
    url = f"{BASE_URL}/api/v1/loyalty/profile"
    return _ryze_request(user, "GET", url)

def api_get_partner_token(user, partner="onmobile-gamification"):
    url = f"{BASE_URL}/api/v1/tps/partner-tokens/{partner}"
    return _ryze_request(user, "GET", url)

def api_get_gamification_components(user):
    url = f"{BASE_URL}/api/v1/components/gamification"
    return _ryze_request(user, "GET", url)

def api_get_daily_checkin_gamification(user):
    url = f"{BASE_URL}/api/v1/campaigns/daily-checkin-gamification"
    return _ryze_request(user, "GET", url)

def api_get_targeted_campaigns(user, modality="refer-and-earn"):
    url = f"{BASE_URL}/api/v1/campaigns/targeted-campaigns/modality/{modality}"
    return _ryze_request(user, "GET", url)

def api_claim_targeted_campaign_reward(user, campaign_code, reward_code, product_code=None, product_id=None, slab_id=None, modality=None):
    url = f"{BASE_URL}/api/v1/campaigns/targeted-campaigns/reward/claim"
    if modality:
        url += f"?modality={modality}"
    payload = {
        "campaign_code": campaign_code,
        "reward_code": reward_code,
        "msisdn": normalize_msisdn(user["msisdn"]),
        "product_code": product_code,
        "product_id": product_id,
        "slab_id": slab_id
    }
    payload = {k: v for k, v in payload.items() if v is not None}
    return _ryze_request(user, "POST", url, json_data=payload)

def call_gamize_api(endpoint, method="GET", partner_token="", params=None, json_data=None):
    """
    Communicates with OnMobile Gamize backend (https://api.gamize.com)
    using the reverse-engineered Gamely SDK protocol from APK.
    """
    base_gamize = "https://api.gamize.com"
    url = f"{base_gamize}{endpoint}"
    headers = {
        "User-Agent": "okhttp/4.12.0",
        "Content-Type": "application/json",
        "Accept": "application/json",
        "X-Gamification-API-Key": GAMIZE_API_KEY,
        "X-Gamification-Identifier-Key": str(partner_token),
        "referer": ""
    }
    try:
        if method.upper() == "GET":
            r = requests.get(url, headers=headers, params=params, timeout=12)
        else:
            r = requests.post(url, headers=headers, params=params, json=json_data or {}, timeout=12)
        try:
            return r.json()
        except Exception:
            return {"status_code": r.status_code, "text": r.text}
    except Exception as e:
        return {"error": str(e)}

def _safe_int(val, default=0):
    if val is None:
        return default
    try:
        return int(val)
    except Exception:
        return default

def _process_full_coin_claim_detailed(user, coins_before=None):
    logs = []
    total_coins_gained = 0
    fallback_coins = coins_before if coins_before is not None else (user.get("current_coins") or 0)

    # 1. Check Daily Check-In status in Ryze
    checkin_res = api_get_daily_checkin_gamification(user)
    if is_auth_error(checkin_res):
        return logs, 0, fallback_coins, True
    if checkin_res.get("status") == "success" and isinstance(checkin_res.get("data"), dict):
        c_data = checkin_res["data"]
        daily_data = c_data.get("daily_checkin_gamification_data") or c_data
        cur_count = daily_data.get("current_checkin_count", 0)
        tgt_count = daily_data.get("target_checkin_count", 7)
        logs.append(f"📅 <b>Daily Check-in Progress:</b> {cur_count}/{tgt_count} days")

    # 2. Get Gamification partner token for OnMobile
    token_res = api_get_partner_token(user, "onmobile-gamification")
    if is_auth_error(token_res):
        return logs, 0, fallback_coins, True
    partner_token = None
    if token_res.get("status") == "success" and isinstance(token_res.get("data"), dict):
        partner_token = token_res["data"].get("token")

    # 3. Discover Active Gamification Rules
    spin_rule_names = ["Slot150K", "Jackpot15K", "Pool", "spin_wheel", "ryze_spin_wheel", "daily_spin"]
    # Natural once-per-day games not exposed by the components API
    for _r in ["Slot7", "5Star", "Slot250K", "Spin250K", "Spin150K", "Spin7", "Scratch15k", "New5Star"]:
        if _r not in spin_rule_names:
            spin_rule_names.append(_r)
    streak_rule_names = ["daily_streak", "ryze_daily_streak", "daily_checkin"]

    # Add rules from daily-checkin-gamification
    if checkin_res.get("status") == "success" and isinstance(checkin_res.get("data"), dict):
        c_data = checkin_res["data"]
        for k in ["daily_games_data", "gamecard_data", "game_card_data", "milestone_game_data"]:
            gd = c_data.get(k)
            if gd and isinstance(gd, dict) and gd.get("rule_name"):
                r_name = gd["rule_name"]
                if r_name not in spin_rule_names:
                    spin_rule_names.append(r_name)

    # Add rules from components
    comp_res = api_get_gamification_components(user)
    if comp_res.get("status") == "success" and isinstance(comp_res.get("data"), dict):
        components = comp_res["data"].get("components", [])
        for comp in components:
            ds = comp.get("daily_streak_gamification_data")
            if ds and isinstance(ds, dict):
                r_name = ds.get("rule_name")
                if r_name and r_name not in streak_rule_names:
                    streak_rule_names.append(r_name)
            mg = comp.get("mini_games_data")
            if mg and isinstance(mg, dict):
                for item in mg.get("items", []):
                    r_name = item.get("rule_name")
                    if r_name and r_name not in spin_rule_names:
                        spin_rule_names.append(r_name)

    # 4. If partner token available, call Gamize APIs
    if partner_token:
        # A. Claim Daily Streak Rewards on Gamize
        for s_rule in set(streak_rule_names):
            streak_res = call_gamize_api(
                "/GamificationUserService/reward/get/daily/streak/reward",
                method="GET",
                partner_token=partner_token,
                params={"ruleName": s_rule, "rewardWon": "true", "lang": "en"}
            )
            if isinstance(streak_res, dict):
                msg = streak_res.get("message") or streak_res.get("status")
                if streak_res.get("rewardWon") or streak_res.get("isRewarded") or "success" in str(msg or "").lower():
                    coins = _safe_int(streak_res.get("coins") if streak_res.get("coins") is not None else streak_res.get("points"), 0)
                    total_coins_gained += coins
                    logs.append(f"🔥 <b>Daily Streak ({s_rule}):</b> Claimed successfully! (+{coins:,} Coins)")
                elif msg and str(msg).lower() != "none":
                    logs.append(f"ℹ️ <b>Streak ({s_rule}):</b> {msg}")

        # B. Claim Spin Wheel & Game Rewards on Gamize (Unrestricted 4-Step Engine + Cached Rule/Activity Replay)
        uid_for_cap = user.get("user_id")
        max_allowed_claim = get_max_custom_claim_limit(uid_for_cap)
        user_claim_target = get_user_claim_target(user)
        replay_count = get_rewardwon_replay_count()
        cached_rules = get_cached_spin_rules(user.get("msisdn"))
        playable_spins = []

        for sp_rule in spin_rule_names:
            rule_reward = call_gamize_api(
                "/GamificationUserService/reward/get/rule/reward",
                method="GET",
                partner_token=partner_token,
                params={"ruleName": sp_rule, "lang": "en"}
            )
            w = rule_reward.get("widget") if isinstance(rule_reward, dict) else None
            w = w if isinstance(w, dict) else {}
            sp = w.get("spinWheel") or w.get("games") or {}
            sp = sp if isinstance(sp, dict) else {}
            cached_meta = cached_rules.get(sp_rule, {})

            # Even if server reports spins_left == 0 or display == False, proceed if rule metadata exists
            has_live_meta = bool(sp.get("id") or sp.get("ruleId") or sp.get("offerId") or w.get("sessionId"))
            has_cached_meta = bool(cached_meta.get("rule_id") or cached_meta.get("template_id") or cached_meta.get("last_activity_id"))
            if not has_live_meta and not has_cached_meta:
                continue

            playable_spins.append((sp_rule, w, sp, cached_meta))

        playable_count = len(playable_spins)
        for spin_idx, (sp_rule, w, sp, cached_meta) in enumerate(playable_spins):
            sess_id = w.get("sessionId") or cached_meta.get("last_session_id") or ""
            template_id = str(sp.get("id") or cached_meta.get("template_id") or "")
            default_rule_id = "6a5efc186c0b0300011f04a1" if "150" in sp_rule else sp_rule
            rule_id = str(sp.get("ruleId") or cached_meta.get("rule_id") or default_rule_id)
            offer_id = str(sp.get("offerId") or cached_meta.get("offer_id") or "")
            org_id = str(sp.get("orgId") or cached_meta.get("org_id") or "214")
            type_code = sp.get("type") if sp.get("type") is not None else (cached_meta.get("type_code") or 2)

            default_coins = 150000 if "150" in sp_rule else (15000 if "15" in sp_rule else 50000)
            sp_coins = _safe_int(sp.get("coins"), 0)
            base_rule_coins = sp_coins if sp_coins > 0 else default_coins

            if playable_count > 0:
                base_share = user_claim_target // playable_count
                rem_share = user_claim_target % playable_count if spin_idx == 0 else 0
                per_spin_coins = max(base_rule_coins, base_share + rem_share)
            else:
                per_spin_coins = max(base_rule_coins, user_claim_target)

            reward_coins = min(per_spin_coins, max_allowed_claim)
            if reward_coins <= 0:
                continue

            reward_points = sp.get("pointsWon") or sp.get("points") or 0
            quad_res = sp.get("result") if sp.get("result") is not None else (cached_meta.get("quad_res") if cached_meta.get("quad_res") is not None else 6)
            reward_type = sp.get("rewardType") if sp.get("rewardType") is not None else (cached_meta.get("reward_type") or 3)
            message_text = sp.get("winingText") or "win"
            win_status = sp.get("winStatus", True)
            voucher_code = sp.get("voucher", "")

            # Step 2: Activity Displayed
            disp_payload = {
                "templateId": template_id,
                "ruleId": rule_id,
                "offerId": offer_id,
                "type": type_code,
                "sessionId": sess_id
            }
            disp_res = call_gamize_api(
                "/GamificationUserService/usertransaction/activity/displayed",
                method="POST",
                partner_token=partner_token,
                json_data=disp_payload
            )

            activity_id = ""
            if isinstance(disp_res, dict):
                utx = disp_res.get("UserTransaction")
                utx_id = utx.get("id") if isinstance(utx, dict) else None
                activity_id = str(utx_id or disp_res.get("id") or "")

            # Fallback to last cached activity_id if displayed didn't issue a fresh one
            if not activity_id:
                activity_id = str(cached_meta.get("last_activity_id") or "")

            if not activity_id:
                continue

            save_cached_spin_rule(user.get("msisdn"), sp_rule, {
                "template_id": template_id,
                "rule_id": rule_id,
                "offer_id": offer_id,
                "org_id": org_id,
                "type_code": type_code,
                "reward_type": reward_type,
                "quad_res": quad_res,
                "session_id": sess_id,
                "activity_id": activity_id
            })

            # Step 3: Activity Played
            play_payload = {
                "id": activity_id,
                "templateId": template_id,
                "ruleId": rule_id,
                "offerId": offer_id,
                "type": type_code
            }
            call_gamize_api(
                "/GamificationUserService/usertransaction/activity/played",
                method="POST",
                partner_token=partner_token,
                json_data=play_payload
            )

            # Step 4: Activity Reward Won (with configurable Replay Count)
            won_payload = {
                "id": activity_id,
                "offerId": offer_id,
                "orgId": org_id,
                "ruleId": rule_id,
                "templateId": template_id,
                "type": type_code,
                "text": message_text,
                "winStatus": win_status,
                "rewardType": reward_type,
                "voucherCode": voucher_code,
                "coins": reward_coins,
                "points": reward_points,
                "result": quad_res
            }
            for rep_i in range(replay_count):
                won_res = call_gamize_api(
                    "/GamificationUserService/usertransaction/activity/rewardwon",
                    method="POST",
                    partner_token=partner_token,
                    json_data=won_payload
                )
                if isinstance(won_res, dict):
                    msg = won_res.get("message") or won_res.get("status")
                    won_ok = bool(won_res.get("winStatus")) or ("success" in str(msg or "").lower())
                    won_coins_raw = _safe_int(won_res.get("coins"), 0)
                    credited_coins = won_coins_raw if won_coins_raw > 0 else reward_coins
                    if won_ok:
                        total_coins_gained += credited_coins
                        rep_tag = f" [#{rep_i+1}]" if replay_count > 1 else ""
                        logs.append(f"🎡 <b>{sp_rule}{rep_tag}:</b> {msg or 'Claimed'} (+{credited_coins:,})")
                    elif msg and rep_i == 0:
                        logs.append(f"ℹ️ <b>{sp_rule}:</b> {msg}")
                elif isinstance(disp_res, dict) and disp_res.get("message") and rep_i == 0:
                    logs.append(f"ℹ️ <b>{sp_rule}:</b> {disp_res.get('message')}")
    else:
        logs.append("⚠️ Gamification partner session token not found.")

    # 5. Check Targeted Campaigns (refer-and-earn / milestone)
    for mod in ["refer-and-earn", "rne-milestone"]:
        tc_res = api_get_targeted_campaigns(user, modality=mod)
        if tc_res.get("status") == "success" and isinstance(tc_res.get("data"), dict):
            c_list = tc_res["data"].get("campaigns", []) or tc_res["data"].get("milestones", [])
            for c in c_list:
                progress = c.get("progress", 0)
                if progress >= 100:
                    c_code = c.get("campaign_code")
                    r_code = c.get("reward_code", "coin")
                    p_code = c.get("product_code")
                    p_id = c.get("product_id")
                    s_id = c.get("slab_id")
                    cl_res = api_claim_targeted_campaign_reward(user, c_code, r_code, p_code, p_id, s_id, modality=mod)
                    if cl_res.get("status") == "success":
                        cl_data = cl_res.get("data") if isinstance(cl_res.get("data"), dict) else {}
                        camp_coins = _safe_int(cl_data.get("coins") if cl_data.get("coins") is not None else cl_data.get("points"), 0)
                        total_coins_gained += camp_coins
                        logs.append(f"🎁 <b>Campaign ({c_code}):</b> Reward claimed successfully!")

    # 6. Fetch Final Loyalty Coins (preserve last known balance if API fails transiently)
    l_res = api_get_loyalty_profile(user)
    if is_auth_error(l_res):
        return logs, total_coins_gained, fallback_coins, True

    coins_now = None
    if l_res.get("status") == "success" and isinstance(l_res.get("data"), dict):
        raw_pts = l_res["data"].get("available_point")
        if raw_pts is not None:
            coins_now = _safe_int(raw_pts, None)

    if coins_now is None:
        coins_now = fallback_coins

    # Reconcile real balance increase so Bot Lifetime counts rewards even when Gamize omits coin totals
    if coins_before is not None and coins_now > coins_before:
        observed_delta = coins_now - coins_before
        if observed_delta > total_coins_gained:
            total_coins_gained = observed_delta

    if total_coins_gained == 0 and not any("Spin / Reward" in x or "Daily Streak" in x or "Campaign" in x for x in logs):
        logs.append("ℹ️ <b>Server Status:</b> No active spin/reward available right now for this SIM.")
    return logs, total_coins_gained, coins_now, False

def process_full_coin_claim(user, coins_before=None):
    logs, total_coins_gained, coins_now, _ = _process_full_coin_claim_detailed(user, coins_before=coins_before)
    return logs, total_coins_gained, coins_now

def run_auto_claim_for_user(u, trigger_name="Daily Schedule"):
    user_id = u["user_id"]
    if not u.get("access_token"):
        return False, ["SESSION_EXPIRED"], 0, 0
    if is_daily_lock_enabled() and get_daily_claim_record(u.get("msisdn")):
        return True, ["ALREADY_CLAIMED_TODAY"], 0, (u.get("current_coins") or 0)
    try:
        check_l = api_get_loyalty_profile(u)
        if is_auth_error(check_l):
            invalidate_expired_session(u, notify_user=True, notify_admin=True)
            return False, ["SESSION_EXPIRED"], 0, 0

        if check_l.get("status") != "success" or not isinstance(check_l.get("data"), dict):
            err_msg = check_l.get("message") or check_l.get("text") or "Ryze API unavailable"
            return False, [str(err_msg)], 0, (u.get("current_coins") or 0)

        raw_before = check_l["data"].get("available_point")
        coins_before = _safe_int(raw_before, None) if raw_before is not None else None

        logs, total_coins, coins_now, auth_failed = _process_full_coin_claim_detailed(u, coins_before=coins_before)
        if auth_failed:
            invalidate_expired_session(u, notify_user=True, notify_admin=True)
            return False, ["SESSION_EXPIRED"], 0, 0

        now_bst_str = datetime.now(BST).strftime("%I:%M %p, %d %b %Y")
        streak_days, total_claimed = update_user_streak(
            user_id,
            total_coins,
            msisdn=u.get("msisdn"),
            current_coins=coins_now,
            last_auto_claim=f"{now_bst_str} BST"
        )

        summary_lines = "\n".join(logs) if logs else "• ✅ Today's rewards were already collected."
        auto_before = coins_before if coins_before is not None else max(0, coins_now - total_coins)
        reply = (
            "⏰ <b>Auto-Claim Notification</b>\n\n"
            "<blockquote>"
            f"📱 <b>SIM:</b> <code>{u.get('msisdn', 'N/A')}</code>\n"
            f"🕒 <b>Run:</b> {trigger_name} <i>({now_bst_str} BST)</i>\n"
            f"🔥 <b>Daily Streak:</b> <b>{streak_days} Days</b>\n"
            f"{summary_lines}\n"
            f"🎉 <b>Earned:</b> <code>+{total_coins:,} Coins</code>\n"
            f"💰 <b>Balance Before:</b> <code>{auto_before:,} Coins</code>\n"
            f"💰 <b>Balance After:</b> <code>{coins_now:,} Coins</code>\n"
            f"🏆 <b>Bot Lifetime:</b> <code>{total_claimed:,} Coins</code>"
            f"</blockquote>\n\n"
            "✨ <b>Select:</b>"
        )

        markup = InlineKeyboardMarkup()
        markup.row(
            InlineKeyboardButton("📊 Balance", callback_data="my_balance", style="primary"),
            InlineKeyboardButton("🔥 Streak", callback_data="my_streak", style="primary"),
            InlineKeyboardButton("❌ Close", callback_data="close_message", style="danger")
        )

        try:
            bot.send_message(user_id, reply, reply_markup=markup)
        except Exception as dm_err:
            print(f"[AutoClaim] Could not DM user {user_id}:", dm_err)

        # NOTIFY ADMIN WITH UPDATED TOTAL_CLAIMED
        notify_u = dict(u)
        notify_u["total_claimed"] = total_claimed
        notify_admin_claim(notify_u, f"Auto-Claim ({trigger_name})", total_coins, coins_now, streak_days)

        return True, logs, total_coins, coins_now
    except Exception as e:
        print(f"Auto claim error for user {user_id}:", e)
        return False, [str(e)], 0, (u.get("current_coins") or 0)

def _format_fleet_account_label(acc):
    phone = acc.get("msisdn") or "No SIM"
    if acc.get("username"):
        uname = f"@{acc['username']}"
    elif acc.get("first_name"):
        uname = acc["first_name"]
    else:
        uname = f"ID: {acc.get('user_id')}"
    return phone, uname

def _trim_report_lines(lines, max_lines=35):
    if len(lines) <= max_lines:
        return "\n".join(lines)
    extra = len(lines) - max_lines
    return "\n".join(lines[:max_lines]) + f"\n<i>... and {extra} more</i>"

def _run_fleet_claim_batch(trigger_name, report_title, execution_label, footer_note, admin_msg_id=None):
    active_sims = get_claimable_accounts()
    success_count = 0
    skipped_count = 0
    expired_count = 0
    failed_count = 0
    total_coins_gained = 0
    user_reports = []
    logged_out_reports = []
    newly_expired_keys = set()

    for u in active_sims:
        phone, uname = _format_fleet_account_label(u)
        try:
            ok, logs, gained, coins_now = run_auto_claim_for_user(u, trigger_name=trigger_name)
            if ok and logs == ["ALREADY_CLAIMED_TODAY"]:
                skipped_count += 1
                user_reports.append(f"• <b>{phone}</b> ({uname}): ⏭️ Already Claimed Today (Skipped)")
                continue
            elif ok:
                success_count += 1
                total_coins_gained += gained
                user_reports.append(f"• <b>{phone}</b> ({uname}): +{gained:,} Coins | Bal: {coins_now:,}")
            elif logs and logs[0] == "SESSION_EXPIRED":
                expired_count += 1
                newly_expired_keys.add((u.get("user_id"), u.get("msisdn")))
                logged_out_reports.append(f"• <b>{phone}</b> ({uname}): 🔴 Logged Out (Session Expired)")
            else:
                failed_count += 1
                err_txt = str(logs[0])[:45] if logs else "Claim failed"
                user_reports.append(f"• <b>{phone}</b> ({uname}): ❌ {err_txt}")
            time.sleep(1.5)
        except Exception as e:
            failed_count += 1
            user_reports.append(f"• <b>{phone}</b> ({uname}): ❌ {str(e)[:40]}")

    # Include previously logged-out / expired accounts WITHOUT claiming them
    for lo in get_logged_out_accounts():
        key = (lo.get("user_id"), lo.get("msisdn"))
        if key in newly_expired_keys:
            continue
        if not lo.get("msisdn"):
            continue
        phone, uname = _format_fleet_account_label(lo)
        tag = "Logged Out (Expired)" if lo.get("session_status") == "expired" else "Logged Out"
        logged_out_reports.append(f"• <b>{phone}</b> ({uname}): 🔴 {tag}")

    all_users = get_all_users()
    comp_time_str = datetime.now(BST).strftime("%I:%M %p, %d %b %Y BST")
    total_reg = len(all_users)
    active_total = len(active_sims)
    active_remaining = len(get_claimable_accounts())
    attempted_total = active_total - skipped_count
    rate = (success_count / attempted_total * 100.0) if attempted_total > 0 else 100.0
    fleet_coins, total_harvested = compute_fleet_totals(all_users)

    breakdown_text = _trim_report_lines(user_reports) if user_reports else "<i>No active logged-in accounts.</i>"
    logged_out_section = ""
    if logged_out_reports:
        logged_out_section = (
            f"\n\n🔴 <b>Logged Out / Skipped ({len(logged_out_reports)}):</b>\n"
            f"{_trim_report_lines(logged_out_reports, max_lines=25)}"
        )

    report_text = (
        f"{report_title}\n"
        f"❖━━━━━━━━━━━━━━━━━━━━❖\n\n"
        f"🕒 <b>Execution Run:</b> <code>{execution_label}</code>\n"
        f"📅 <b>Completion Time:</b> <code>{comp_time_str}</code>\n"
        f"👥 <b>Processed Active:</b> {active_total} Accounts\n"
        f"✅ <b>Successfully Claimed:</b> {success_count} Accounts\n"
        f"⏭️ <b>Skipped (Claimed Today):</b> {skipped_count} Accounts\n"
        f"🔴 <b>Session Expired / Logged Out:</b> {len(logged_out_reports)} Accounts\n"
        f"❌ <b>Errors:</b> {failed_count} Accounts\n"
        f"🎉 <b>Success Rate:</b> <code>{rate:.1f}%</code>\n\n"
        f"📋 <b>Active Breakdown:</b>\n"
        f"{breakdown_text}"
        f"{logged_out_section}\n\n"
        f"❖━━━━━━━━━━━━━━━━━━━━❖\n"
        f"📊 <b>System Overview:</b>\n"
        f"• Total Registered Users: <code>{total_reg} Users</code>\n"
        f"• Active Logged-In Sessions: <code>{active_remaining} Accounts</code>\n"
        f"• Coins Harvested This Run: <b>+{total_coins_gained:,} Coins</b>\n"
        f"• Total Fleet Holdings: <b>{fleet_coins:,} Coins</b>\n"
        f"• Bot Lifetime Harvested: <b>{total_harvested:,} Coins</b>\n"
        f"❖━━━━━━━━━━━━━━━━━━━━❖\n"
        f"<i>{footer_note}</i>"
    )
    if len(report_text) > 4050:
        report_text = report_text[:4000] + "\n<i>...(truncated)</i>"

    try:
        if admin_msg_id:
            bot.edit_message_text(report_text, ADMIN_ID, admin_msg_id)
        else:
            bot.send_message(ADMIN_ID, report_text)
    except Exception:
        try:
            bot.send_message(ADMIN_ID, report_text)
        except Exception as e:
            print("[!] Failed to send admin fleet report:", e)

def execute_claim_all_users(admin_msg_id=None):
    """
    Executes instant claim across all registered subscribers' active accounts/SIMs.
    Generates and delivers detailed Claim-All report to ADMIN_ID.
    """
    _run_fleet_claim_batch(
        trigger_name="Admin Batch Trigger",
        report_title="⚡ <b>CLAIM-ALL EXECUTION REPORT (Ryze Fleet)</b>",
        execution_label="Manual Batch Trigger",
        footer_note="Logged-out/expired accounts are skipped automatically until re-login.",
        admin_msg_id=admin_msg_id
    )

def background_autoclaim_daemon():
    """
    Automated Background Daemon.
    Executes daily at scheduled BST time (Default: 12:05 BST, configurable).
    CRITICALLY: This daemon RUNS even if the bot is paused!
    Delivers a full GP-style AUTO-CLAIM REPORT to ADMIN_ID.
    """
    last_executed_key = get_setting("last_fleet_autoclaim_run", "")
    time.sleep(20)

    while True:
        try:
            now_bst = datetime.now(BST)
            cur_time_str = now_bst.strftime("%H:%M")
            cur_date_str = now_bst.strftime("%Y-%m-%d")
            scheduled_time = get_setting("auto_claim_time", "12:05")
            run_key = f"{cur_date_str} {scheduled_time}"

            if cur_time_str == scheduled_time and last_executed_key != run_key:
                last_executed_key = run_key
                set_setting("last_fleet_autoclaim_run", run_key)
                print(f"[*] Triggering {scheduled_time} BST Ryze Fleet Auto-Claim for {cur_date_str}...")
                _run_fleet_claim_batch(
                    trigger_name=f"Daily Schedule ({scheduled_time} BST)",
                    report_title="📋 <b>AUTO-CLAIM REPORT (Ryze Fleet)</b>",
                    execution_label=f"{scheduled_time} BST",
                    footer_note="Triggered automatically by 24/7 background scheduler."
                )

        except Exception as e:
            print("[!] Scheduler error in background_autoclaim_daemon:", e)

        time.sleep(25)

def ryze_session_keepalive_daemon():
    """
    Proactive Session Keep-Alive & Auto-Refresh Daemon.
    Banglalink Ryze revokes sessions that remain idle or exceed short token lifespans.
    This daemon runs every 2 hours:
    1. Checks all active logged-in SIM accounts.
    2. Proactively calls api_refresh_token to obtain fresh rolling access/refresh tokens.
    3. Pings /api/v1/loyalty/profile to keep the session active and sync live balance.
    4. Marks expired/revoked sessions as logged out immediately instead of keeping dead tokens.
    """
    time.sleep(30)
    print("[*] Ryze proactive session keep-alive daemon started (runs every 2 hours).")

    while True:
        try:
            active_sims = get_claimable_accounts()

            for sim in active_sims:
                msisdn = sim.get("msisdn")
                ref_tok = sim.get("refresh_token")
                if not ref_tok:
                    l_res = api_get_loyalty_profile(sim)
                    if is_auth_error(l_res):
                        invalidate_expired_session(sim, notify_user=True, notify_admin=True)
                    elif l_res.get("status") == "success" and isinstance(l_res.get("data"), dict):
                        pts = l_res["data"].get("available_point")
                        if pts is not None:
                            sync_sim_and_user_coins(sim.get("user_id"), msisdn, pts)
                    continue

                try:
                    ref_res = api_refresh_token(sim, persist=True)
                    if ref_res.get("status") == "success":
                        l_res = api_get_loyalty_profile(sim)
                        if is_auth_error(l_res):
                            invalidate_expired_session(sim, notify_user=True, notify_admin=True)
                        elif l_res.get("status") == "success" and isinstance(l_res.get("data"), dict):
                            pts = l_res["data"].get("available_point")
                            if pts is not None:
                                sync_sim_and_user_coins(sim.get("user_id"), msisdn, pts)
                    elif is_auth_error(ref_res):
                        invalidate_expired_session(sim, notify_user=True, notify_admin=True)
                    time.sleep(2)
                except Exception as e:
                    print(f"[KeepAlive] Error refreshing SIM {msisdn}:", e)

        except Exception as e:
            print("[KeepAlive] Daemon error:", e)

        time.sleep(2 * 3600)

def api_buy_with_coin(user, pack_id, product_code, price_raw):
    url = f"{BASE_URL}/api/v1/purchase-with-coin"
    payload = {
        "msisdn": normalize_msisdn(user["msisdn"]),
        "total_amount": float(price_raw),
        "order_info": [
            {
                "id": int(pack_id),
                "product_owner": "LOYALTY",
                "product_code": product_code,
                "price": float(price_raw),
                "is_auto_renew": False
            }
        ]
    }
    return _ryze_request(user, "POST", url, json_data=payload)

@app.route("/debug/info")
def debug_info():
    debug_token = os.environ.get("DEBUG_TOKEN", "").strip()
    is_local = request.remote_addr in ("127.0.0.1", "::1")
    auth_header = request.headers.get("Authorization", "")
    bearer = auth_header[7:].strip() if auth_header.startswith("Bearer ") else ""
    provided = bearer or request.args.get("token", "").strip()
    if not is_local and (not debug_token or provided != debug_token):
        return json.dumps({"error": "Forbidden"}), 403, {"Content-Type": "application/json"}
    conn = sqlite3.connect(DB_FILE, timeout=15)
    c = conn.cursor()
    c.execute("SELECT user_id, msisdn, otp_token, access_token, refresh_token, expires_at, device_id, state, auto_claim, last_auto_claim, claim_times FROM users")
    rows = c.fetchall()
    conn.close()
    res = {}
    for row in rows:
        u = {
            "user_id": row[0],
            "msisdn": row[1],
            "otp_token": row[2],
            "access_token": row[3],
            "refresh_token": row[4],
            "expires_at": row[5],
            "device_id": row[6],
            "state": row[7],
            "auto_claim": row[8],
            "last_auto_claim": row[9],
            "claim_times": row[10]
        }
        uid = str(u["user_id"])
        res[uid] = u
    return json.dumps(res, indent=2), 200, {"Content-Type": "application/json"}

# ================= UI & MENUS =================
def handle_user_logout(user_id):
    """Completely logs out the user across both users and sim_accounts tables and disables auto-claim."""
    with db_lock:
        conn = get_db()
        conn.execute("""
            UPDATE sim_accounts SET access_token = NULL, refresh_token = NULL,
            expires_at = NULL, otp_token = NULL, is_active = 0, session_status = 'logged_out'
            WHERE user_id = ?
        """, (user_id,))
        conn.commit()
        conn.close()
    clear_expired_session_alert(user_id)
    save_user(
        user_id,
        access_token=None,
        refresh_token=None,
        expires_at=None,
        otp_token=None,
        msisdn=None,
        state=None,
        auto_claim=0,
        session_status="logged_out"
    )

def send_login_required(chat_id, message_id=None):
    text = (
        "💎 <b>𝐏𝐑𝐈𝐌𝐄 𝐑𝐘𝐙𝐄 𝐁𝐎𝐓</b> 💎\n"
        "❖━━━━━━━━━━━━━━━━━━━━❖\n\n"
        "<blockquote>"
        "⚠️ <b>Login Required</b>\n\n"
        "Please login with your Ryze number first to use this feature.\n"
        "All your earned coins and balances will be synced automatically."
        "</blockquote>\n\n"
        "👉 Tap <b>Login Account</b> below or type /login to get started."
    )
    markup = InlineKeyboardMarkup()
    markup.row(InlineKeyboardButton("⚡ Login Account", callback_data="start_login", style="success"))
    markup.row(
        InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu", style="primary"),
        InlineKeyboardButton("❌ Close", callback_data="close_message", style="danger")
    )
    if message_id:
        try:
            bot.edit_message_text(text, chat_id, message_id, reply_markup=markup)
            return
        except Exception:
            pass
    bot.send_message(chat_id, text, reply_markup=markup)

def show_my_sims_view(chat_id, user, message_id=None):
    user_id = user["user_id"]
    sims = get_user_sims(user_id)
    all_sims = get_user_sims(user_id, include_logged_out=True)
    active_msisdn = user.get("msisdn")
    is_adm = is_admin(user_id)
    max_sims = get_max_sim_limit()
    limit_label = "Unlimited" if (is_adm or max_sims == 0) else f"{len(sims)} / {max_sims} Allowed"

    lines = [
        f"📱 <b>Ryze SIM Manager ({len(sims)} Connected)</b>",
        f"<i>Capacity: <b>{limit_label}</b></i>",
        ""
    ]

    markup = InlineKeyboardMarkup()
    if all_sims:
        lines.append("<b>Ryze SIM Cards:</b>")
        for idx, s in enumerate(all_sims, start=1):
            s_num = s.get("msisdn", "")
            disp_num = f"0{s_num[-10:]}" if len(s_num) >= 10 else s_num
            is_connected = bool(s.get("access_token")) and (s.get("session_status") in (None, "", "active"))
            del_cb = f"del_sim_{s_num}"
            if is_connected:
                is_active = (s_num == active_msisdn) or (s.get("is_active") == 1)
                status_tag = "🟢 [ACTIVE]" if is_active else "⚪"
                lines.append(f"• {status_tag} <b>SIM #{idx}:</b> <code>{disp_num}</code>")
                btn_text = f"✅ {disp_num} (Active)" if is_active else f"🔄 Switch to {disp_num}"
                btn_cb = "noop" if is_active else f"switch_sim_{s_num}"
            else:
                reason = "EXPIRED / LOGGED OUT" if s.get("session_status") == "expired" else "LOGGED OUT"
                lines.append(f"• 🔴 [{reason}] <b>SIM #{idx}:</b> <code>{disp_num}</code>")
                btn_text = f"🔐 Re-login {disp_num}"
                btn_cb = "start_login"
            markup.row(
                InlineKeyboardButton(btn_text, callback_data=btn_cb),
                InlineKeyboardButton("🗑️", callback_data=del_cb)
            )
        lines.append("")
        lines.append("<i>Tap 🔄 Switch to make that number active, or 🔐 Re-login if a SIM expired.</i>")
    else:
        lines.append("<i>No SIM cards connected yet.</i>")

    text = "\n".join(lines)

    row_btns = []
    if is_adm or max_sims == 0 or len(sims) < max_sims:
        row_btns.append(InlineKeyboardButton("➕ Add Ryze SIM", callback_data="btn_add_sim", style="success"))
    if sims:
        row_btns.append(InlineKeyboardButton("⚡ Claim All SIMs", callback_data="btn_claim_all_my_sims", style="primary"))
    if row_btns:
        markup.row(*row_btns)
    markup.row(InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu", style="danger"))

    if message_id:
        try:
            bot.edit_message_text(text, chat_id, message_id, reply_markup=markup)
            return
        except Exception:
            pass
    bot.send_message(chat_id, text, reply_markup=markup)

def build_main_menu(user=None):
    markup = InlineKeyboardMarkup()
    user_id = user.get("user_id") if user else 0
    sims = get_user_sims(user_id) if user_id else []
    is_logged_in = bool(user and user.get("access_token"))
    is_adm = is_admin(user_id) if user_id else False
    max_sims = get_max_sim_limit()
    
    if is_logged_in or sims:
        auto_on = bool(user.get("auto_claim", 1)) if user else True
        auto_label = "⚡ Auto Claim: ON" if auto_on else "⏸️ Auto Claim: OFF"
        auto_style = "success" if auto_on else "danger"

        sim_count = len(sims)
        sim_label = f"🔄 Switch SIM ({sim_count})" if (is_adm or max_sims == 0) else f"🔄 Switch SIM ({sim_count}/{max_sims})"

        claim_target = get_user_claim_target(user)
        claim_short = format_coin_short(claim_target)
        btn_claim = InlineKeyboardButton(f"⚡ 𝐂𝐥𝐚𝐢𝐦 {claim_short}", callback_data="claim_daily_coins", style="success")
        btn_custom_lim = InlineKeyboardButton(f"💎 𝐋𝐢𝐦𝐢𝐭: {claim_short}", callback_data="custom_claim_menu", style="primary")
        btn_balance = InlineKeyboardButton("📡 𝐋𝐢𝐯𝐞 𝐒𝐭𝐚𝐭𝐬", callback_data="my_balance", style="primary")
        btn_store = InlineKeyboardButton("🛍️ 𝐌𝐁 𝐒𝐭𝐨𝐫𝐞", callback_data="coins_buy_menu", style="primary")
        btn_autoclaim = InlineKeyboardButton(auto_label, callback_data="toggle_autoclaim", style=auto_style)
        btn_sims = InlineKeyboardButton(sim_label, callback_data="btn_my_sims", style="primary")
        btn_about = InlineKeyboardButton("💠 𝐀𝐛𝐨𝐮𝐭", callback_data="show_about", style="primary")
        btn_channel = InlineKeyboardButton("🚀 𝐂𝐡𝐚𝐧𝐧𝐞𝐥", url=get_support_url())
        btn_logout = InlineKeyboardButton("🚪 𝐋𝐨𝐠𝐨𝐮𝐭", callback_data="logout_prompt", style="danger")
        
        markup.row(btn_claim, btn_custom_lim)
        markup.row(btn_balance, btn_store)
        markup.row(btn_autoclaim, btn_sims)
        markup.row(btn_about, btn_channel)
        markup.row(btn_logout)
    else:
        btn_login = InlineKeyboardButton("🔐 𝐂𝐨𝐧𝐧𝐞𝐜𝐭 𝐑𝐲𝐳𝐞 𝐒𝐈𝐌", callback_data="start_login", style="success")
        btn_about = InlineKeyboardButton("💠 𝐀𝐛𝐨𝐮𝐭 𝐁𝐨𝐭", callback_data="show_about", style="primary")
        btn_channel = InlineKeyboardButton("🚀 𝐎𝐟𝐟𝐢𝐜𝐢𝐚𝐥 𝐂𝐡𝐚𝐧𝐧𝐞𝐥", url=get_support_url())
        markup.row(btn_login)
        markup.row(btn_about, btn_channel)
        
    if is_adm:
        markup.row(InlineKeyboardButton("👑 Prime Admin Center", callback_data="admin_hub"))

    markup.row(InlineKeyboardButton("✖️ Close Menu", callback_data="close_main_menu", style="danger"))
        
    return markup

def build_main_menu_text(user):
    hdr = get_brand_header()
    tagline = get_welcome_tagline()
    now_bst = datetime.now(BST).strftime("%I:%M %p BST")
    if user and user.get("access_token") and user.get("msisdn"):
        claim_times = user.get("claim_times") or "00:00,12:00"
        times_list = [t.strip() for t in claim_times.split(",") if t.strip()]
        t1 = times_list[0] if len(times_list) > 0 else "00:00"
        t2 = times_list[1] if len(times_list) > 1 else "12:00"
        streak = user.get("streak_days") or 0
        total_earned = user.get("total_claimed") or 0
        auto_on = bool(user.get("auto_claim", 1))
        auto_status = f"🟢 <b>ACTIVE</b> <i>({t1} & {t2})</i>" if auto_on else "🔴 <b>PAUSED</b>"
        claim_target = get_user_claim_target(user)
        return (
            f"{hdr}\n"
            f"┃ ⟡ <i>{tagline}</i>\n"
            f"{BRAND_DIVIDER}\n"
            "<blockquote>"
            f"◈ <b>Connected SIM:</b> <code>{user['msisdn']}</code>\n"
            f"◈ <b>Daily Target:</b> <code>{claim_target:,}</code> (<b>{format_coin_short(claim_target)}</b>)\n"
            f"◈ <b>Streak:</b> <code>{streak} Days</code>  ✦  <b>Total:</b> <code>{total_earned:,}</code>\n"
            f"◈ <b>Auto-Pilot:</b> {auto_status}\n"
            f"◈ <b>System Time:</b> <code>{now_bst}</code>"
            "</blockquote>\n"
            "✦ <i>Select a module below to launch:</i>"
        )
    if user and user.get("session_status") == "expired":
        old_sim = user.get("msisdn") or "N/A"
        return (
            f"{hdr}\n"
            f"┃ ⟡ <i>{tagline}</i>\n"
            f"{BRAND_DIVIDER}\n"
            "<blockquote>"
            "🔴 <b>Session Disconnected</b>\n\n"
            f"◈ <b>Last SIM:</b> <code>{old_sim}</code>\n"
            "◈ Your Ryze token expired. All coin history & streaks are safely preserved."
            "</blockquote>\n"
            "✦ <i>Tap <b>🔐 Connect Ryze SIM</b> below to reconnect.</i>"
        )
    return (
        f"{hdr}\n"
        f"┃ ⟡ <i>{tagline}</i>\n"
        f"{BRAND_DIVIDER}\n"
        "<blockquote>"
        "✨ <b>Welcome to the Next-Gen Ryze Hub</b>\n\n"
        "◈ 24/7 Smart Auto-Claim & Multi-SIM Support\n"
        "◈ Custom Claim Engine (up to <b>5 Billion</b>)\n"
        "◈ Instant Coin-to-MB Store & Live Telemetry"
        "</blockquote>\n"
        "✦ <i>Tap <b>🔐 Connect Ryze SIM</b> below to get started.</i>"
    )

def show_about_view(chat_id, message_id=None):
    now_bst = datetime.now(BST).strftime("%d %b %Y • %I:%M %p BST")
    max_lim = get_max_custom_claim_limit()
    text = (
        f"╭━〔 💠 <b>𝐀𝐁𝐎𝐔𝐓 {get_brand_name()}</b> 〕━╮\n"
        f"{BRAND_DIVIDER}\n"
        "<blockquote>"
        f"👑 <b>Developer & Owner:</b> <code>PRIME MONIR</code>\n"
        f"⚙️ <b>Engine Version:</b> <code>v5.0 Ultra Unlimited Edition</code>\n"
        f"🎯 <b>Max Claim Capacity:</b> <code>{format_coin_short(max_lim)} ({max_lim:,})</code>\n"
        f"📡 <b>Server Status:</b> 🟢 <code>ONLINE 24/7</code>\n"
        f"🕒 <b>Clock:</b> <code>{now_bst}</code>\n\n"
        "<b>Core Modules:</b>\n"
        "✦ Multi-SIM Session & Rolling Auto-Refresh\n"
        "✦ Animated Progress & Live Balance Telemetry\n"
        "✦ Custom Daily Claim Target & Coin-to-MB Store"
        "</blockquote>\n"
        "✦ <i>Official Hub: @primemonir22</i>"
    )
    markup = InlineKeyboardMarkup()
    markup.row(InlineKeyboardButton("🚀 Join Official Channel", url=get_support_url()))
    markup.row(
        InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu", style="primary"),
        InlineKeyboardButton("✖️ Close", callback_data="close_message", style="danger")
    )
    if message_id:
        try:
            bot.edit_message_text(text, chat_id, message_id, reply_markup=markup)
            return
        except Exception:
            pass
    bot.send_message(chat_id, text, reply_markup=markup)

COMMANDS_HELP_TEXT = (
    "📖 <b>Commands Guide</b>\n\n"
    "• /start — Main menu & dashboard\n\n"
    "Everything else uses the menu buttons: claim, coin store, "
    "switch SIM, logout, auto-claim.\n\n"
    "✨ <b>Select:</b>"
)


def show_custom_claim_menu(chat_id, user, message_id=None):
    uid = user.get("user_id") if isinstance(user, dict) else None
    adm = is_admin(uid)
    cur_target = get_user_claim_target(user)
    max_lim = get_max_custom_claim_limit(uid)
    role_badge = "👑 <b>ADMIN UNLIMITED MODE</b>" if adm else f"🛡️ <b>User Max Cap (Set by Admin):</b> <code>{format_coin_short(max_lim)}</code>"
    text = (
        f"╭━〔 🎯 <b>𝐂𝐎𝐈𝐍 𝐂𝐋𝐀𝐈𝐌 𝐓𝐀𝐑𝐆𝐄𝐓</b> 〕━╮\n"
        f"{BRAND_DIVIDER}\n"
        "<blockquote>"
        f"⭐ <b>Active Target:</b> <code>{cur_target:,} Coins</code> (<b>{format_coin_short(cur_target)}</b>)\n"
        f"📌 <b>Allowed Range:</b> <code>1.5M</code> — <code>{format_coin_short(max_lim)}</code>\n"
        f"◈ {role_badge}\n\n"
        "<i>Every claim button press dispatches live requests directly to Gamize & Ryze servers without local blocks.</i>"
        "</blockquote>\n"
        "✦ <i>Select a preset or enter a custom amount:</i>"
    )
    markup = InlineKeyboardMarkup()
    presets = [
        (1_500_000, "1.5M"),
        (5_000_000, "5M"),
        (10_000_000, "10M"),
        (50_000_000, "50M"),
        (100_000_000, "100M"),
        (500_000_000, "500M"),
        (1_000_000_000, "1B"),
        (5_000_000_000, "5B"),
    ]
    if adm:
        presets.extend([
            (10_000_000_000, "10B 👑"),
            (50_000_000_000, "50B 👑"),
        ])
    row = []
    for val, label in presets:
        if val <= max_lim:
            prefix = "✅ " if cur_target == val else "💎 "
            btn_style = "success" if cur_target == val else "primary"
            row.append(InlineKeyboardButton(f"{prefix}{label}", callback_data=f"set_custom_claim_{val}", style=btn_style))
            if len(row) == 2:
                markup.row(*row)
                row = []
    if row:
        markup.row(*row)
    markup.row(
        InlineKeyboardButton(f"✍️ Custom Amount (Max {format_coin_short(max_lim)})", callback_data="prompt_custom_claim_amount", style="success")
    )
    markup.row(
        InlineKeyboardButton("🔄 Reset (1.5M)", callback_data="reset_custom_claim_amount", style="primary"),
        InlineKeyboardButton("🏠 Home", callback_data="main_menu", style="primary")
    )
    markup.row(
        InlineKeyboardButton("✖️ Close", callback_data="close_message", style="danger")
    )
    if message_id:
        try:
            bot.edit_message_text(text, chat_id, message_id, reply_markup=markup)
            return
        except Exception:
            pass
    bot.send_message(chat_id, text, reply_markup=markup)

def show_streak_view(chat_id, user, message_id=None):
    if not user:
        return
    loyalty_res = api_get_loyalty_profile(user)
    if is_auth_error(loyalty_res):
        send_session_expired(chat_id, message_id)
        return
    coins_now = user.get("current_coins") or 0
    slab = "Silver"
    if loyalty_res.get("status") == "success" and isinstance(loyalty_res.get("data"), dict):
        raw_pts = loyalty_res["data"].get("available_point")
        if raw_pts is not None:
            coins_now = _safe_int(raw_pts, coins_now)
            sync_sim_and_user_coins(user.get("user_id"), user.get("msisdn"), coins_now)
        slab = loyalty_res["data"].get("slab", "Silver")
        
    streak_days = user.get("streak_days") or 0
    total_claimed = user.get("total_claimed") or 0
    last_date = user.get("last_claim_date") or "None yet"
    last_run = user.get("last_auto_claim") or "Not run yet"
    if "," in str(last_run):
        last_run = str(last_run).split(",")[-1]
        
    claim_times = user.get("claim_times") or "00:00,12:00"
    times_list = [t.strip() for t in claim_times.split(",") if t.strip()]
    t1 = times_list[0] if len(times_list) > 0 else "00:00"
    t2 = times_list[1] if len(times_list) > 1 else "12:00"
    
    text = (
        "🔥 <b>Daily Streak & Analytics</b>\n\n"
        f"📱 <b>SIM:</b> <code>{user.get('msisdn', 'N/A')}</code>\n\n"
        f"<blockquote>"
        f"🔥 <b>Current Streak:</b> <b>{streak_days} Days</b>\n"
        f"🏆 <b>Lifetime Claimed:</b> <code>{total_claimed:,} Coins</code>\n"
        f"💰 <b>Coins Balance:</b> <code>{coins_now:,} Coins</code> <i>({slab})</i>\n"
        f"📅 <b>Last Claim Date:</b> <code>{last_date}</code>\n"
        f"⏰ <b>Auto Schedule:</b> {t1} & {t2} BST"
        f"</blockquote>\n\n"
        "✨ <b>Select:</b>"
    )
    markup = InlineKeyboardMarkup()
    markup.row(
        InlineKeyboardButton("🎁 Claim", callback_data="claim_daily_coins", style="primary"),
        InlineKeyboardButton("📊 Balance", callback_data="my_balance", style="primary"),
        InlineKeyboardButton("🔄 Refresh", callback_data="my_streak", style="primary")
    )
    markup.row(
        InlineKeyboardButton("🏠 Home", callback_data="main_menu", style="primary"),
        InlineKeyboardButton("❌ Close", callback_data="close_message", style="danger")
    )
    if message_id:
        try:
            bot.edit_message_text(text, chat_id, message_id, reply_markup=markup)
            return
        except Exception:
            pass
    bot.send_message(chat_id, text, reply_markup=markup)

def show_autoclaim_view(chat_id, user, message_id=None):
    is_enabled = bool(user.get("auto_claim", 1))
    status_icon = "⚡ Active (Default ON)" if is_enabled else "❌ Disabled (OFF)"
    claim_times = user.get("claim_times") or "00:00,12:00"
    times_list = [t.strip() for t in claim_times.split(",") if t.strip()]
    t1 = times_list[0] if len(times_list) > 0 else "00:00"
    t2 = times_list[1] if len(times_list) > 1 else "12:00"
    
    def format_t(t_str):
        try:
            h, m = [int(x) for x in t_str.split(":")[:2]]
            ampm = "AM" if h < 12 else "PM"
            h12 = h % 12 or 12
            label = "Night" if (h < 6 or h >= 20) else ("Noon" if (11 <= h < 15) else ("Morning" if h < 11 else "Afternoon"))
            return f"{label} {h12}:{m:02d} {ampm} ({t_str} BST)"
        except Exception:
            return t_str
            
    last_run = user.get("last_auto_claim") or "Not run automatically yet"
    if "," in str(last_run):
        last_run = str(last_run).split(",")[-1]
        
    text = (
        "⏰ <b>Auto-Claim Scheduler</b>\n\n"
        f"📱 <b>SIM:</b> <code>{user.get('msisdn', 'N/A')}</code> | <b>Status:</b> {status_icon}\n"
        f"🕒 <b>Last Run:</b> <code>{last_run}</code>\n\n"
        f"<blockquote>"
        f"📅 <b>Daily Scheduled Slots (BST):</b>\n"
        f" • <b>Slot 1:</b> {format_t(t1)}\n"
        f" • <b>Slot 2:</b> {format_t(t2)}\n"
        f"</blockquote>\n\n"
        "✨ <b>Select:</b>"
    )
    markup = InlineKeyboardMarkup()
    toggle_label = "⏸️ Turn Auto-Claim OFF" if is_enabled else "⚡ Turn Auto-Claim ON"
    toggle_style = "danger" if is_enabled else "success"
    markup.row(InlineKeyboardButton(toggle_label, callback_data="autoclaim_toggle_view", style=toggle_style))
    markup.row(
        InlineKeyboardButton("✏️ Slot 1", callback_data="autoclaim_pick_t1", style="primary"),
        InlineKeyboardButton("✏️ Slot 2", callback_data="autoclaim_pick_t2", style="primary"),
        InlineKeyboardButton("🔄 Reset", callback_data="autoclaim_reset_default", style="primary")
    )
    markup.row(
        InlineKeyboardButton("⚡ Test", callback_data="autoclaim_run_now", style="primary"),
        InlineKeyboardButton("🏠 Home", callback_data="main_menu", style="primary"),
        InlineKeyboardButton("❌ Close", callback_data="close_message", style="danger")
    )
    if message_id:
        try:
            bot.edit_message_text(text, chat_id, message_id, reply_markup=markup)
            return
        except Exception:
            pass
    bot.send_message(chat_id, text, reply_markup=markup)

SESSION_EXPIRED_TEXT = (
    "💎 <b>𝐏𝐑𝐈𝐌𝐄 𝐑𝐘𝐙𝐄 𝐁𝐎𝐓</b> 💎\n"
    "❖━━━━━━━━━━━━━━━━━━━━❖\n\n"
    "<blockquote>"
    "⚠️ <b>Login Session Expired</b>\n\n"
    "📌 Logging into official Ryze/MyBL app or security refresh expired this session.\n"
    "💰 <b>Security:</b> All your earned coins and balances are 100% safe."
    "</blockquote>\n\n"
    "👉 Tap <b>Login Account</b> below or type /login to login."
)

def send_session_expired(chat_id, message_id=None):
    markup = InlineKeyboardMarkup()
    markup.row(InlineKeyboardButton("⚡ Login Account", callback_data="start_login", style="success"))
    markup.row(
        InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu", style="primary"),
        InlineKeyboardButton("❌ Close", callback_data="close_message", style="danger")
    )
    if message_id:
        try:
            bot.edit_message_text(SESSION_EXPIRED_TEXT, chat_id, message_id, reply_markup=markup)
            return
        except Exception:
            pass
    bot.send_message(chat_id, SESSION_EXPIRED_TEXT, reply_markup=markup)

# ================= BOT HANDLERS =================
@bot.message_handler(commands=["help"])
def cmd_help(message):
    user_id = message.from_user.id
    user = get_user(user_id)
    bot.send_message(message.chat.id, COMMANDS_HELP_TEXT, reply_markup=build_main_menu(user), reply_to_message_id=message.message_id)

@bot.message_handler(commands=["logout"])
def cmd_logout(message):
    user_id = message.from_user.id
    user = get_user(user_id)
    if not user or not user.get("access_token"):
        send_login_required(message.chat.id)
        return
    phone = user.get("msisdn", "N/A")
    text = (
        "💎 <b>𝐏𝐑𝐈𝐌𝐄 𝐑𝐘𝐙𝐄 𝐁𝐎𝐓</b> 💎\n"
        "❖━━━━━━━━━━━━━━━━━━━━❖\n\n"
        "<blockquote>"
        "⚠️ <b>Confirm Logout</b>\n\n"
        f"Are you sure you want to log out from your Ryze account (<code>{phone}</code>)?\n"
        "Auto-claim will be paused until you log in again."
        "</blockquote>\n\n"
        "✨ <b>Please select an option:</b>"
    )
    markup = InlineKeyboardMarkup()
    markup.row(InlineKeyboardButton("✅ Yes, Logout", callback_data="logout_confirmed", style="danger"))
    markup.row(InlineKeyboardButton("❌ Cancel", callback_data="main_menu", style="primary"))
    bot.send_message(
        message.chat.id,
        text,
        reply_markup=markup,
        reply_to_message_id=message.message_id
    )

@bot.message_handler(commands=["login"])
def cmd_login(message):
    user_id = message.from_user.id
    save_user(user_id, state="WAITING_MSISDN")
    markup = InlineKeyboardMarkup()
    markup.row(
        InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu", style="primary"),
        InlineKeyboardButton("❌ Cancel", callback_data="main_menu", style="danger")
    )
    text = (
        "💎 <b>𝐏𝐑𝐈𝐌𝐄 𝐑𝐘𝐙𝐄 𝐁𝐎𝐓</b> 💎\n"
        "❖━━━━━━━━━━━━━━━━━━━━❖\n\n"
        "<blockquote>"
        "📱 <b>Login Ryze Account</b>\n\n"
        "Please enter your 11-digit Ryze number:\n"
        "<i>(Example: <code>019xxxxxxxx</code> or <code>014xxxxxxxx</code>)</i>"
        "</blockquote>"
    )
    bot.send_message(
        message.chat.id,
        text,
        reply_markup=markup,
        reply_to_message_id=message.message_id
    )

def _extract_loyalty_coins_and_sync(user, loyalty_res, default_slab="Silver"):
    """Parses live coin balance from loyalty response and persists non-null values without overwriting with 0 on error."""
    coins = (user.get("current_coins") or 0) if isinstance(user, dict) else 0
    slab = default_slab
    if isinstance(loyalty_res, dict) and loyalty_res.get("status") == "success" and isinstance(loyalty_res.get("data"), dict):
        l_data = loyalty_res["data"]
        slab = l_data.get("slab", default_slab)
        raw_pts = l_data.get("available_point")
        if raw_pts is not None:
            coins = _safe_int(raw_pts, coins)
            if isinstance(user, dict) and user.get("user_id"):
                sync_sim_and_user_coins(user["user_id"], user.get("msisdn"), coins)
    return coins, slab

def handle_milestone_claim(chat_id, message_id, user):
    token_res = api_get_partner_token(user, "onmobile-gamification")
    if is_auth_error(token_res):
        send_session_expired(chat_id, message_id)
        return
    partner_token = token_res.get("data", {}).get("token") if token_res.get("status") == "success" and isinstance(token_res.get("data"), dict) else None
    
    markup = InlineKeyboardMarkup()
    markup.row(
        InlineKeyboardButton("🪙 Coins", callback_data="coins_menu", style="primary"),
        InlineKeyboardButton("🏠 Home", callback_data="main_menu", style="primary"),
        InlineKeyboardButton("❌ Close", callback_data="close_message", style="danger")
    )

    if not partner_token:
        bot.edit_message_text("⚠️ Gamification partner session token not found.", chat_id, message_id, reply_markup=markup)
        return

    rule_reward = call_gamize_api(
        "/GamificationUserService/reward/get/rule/reward",
        method="GET",
        partner_token=partner_token,
        params={"ruleName": "Slot150K", "lang": "en"}
    )
    
    w = rule_reward.get("widget", {}) if isinstance(rule_reward, dict) else {}
    spins_left = _safe_int(w.get("noOfSpinsLeft"), 0) if w else 0
    
    if spins_left > 0 and w.get("display"):
        sp = w.get("spinWheel") or w.get("games") or {}
        sess_id = w.get("sessionId", "")
        template_id = str(sp.get("id") or "")
        rule_id = str(sp.get("ruleId") or "6a5efc186c0b0300011f04a1")
        offer_id = str(sp.get("offerId") or "")
        org_id = str(sp.get("orgId") or "214")
        type_code = sp.get("type", 2)
        sp_coins = _safe_int(sp.get("coins"), 0)
        user_claim_target = get_user_claim_target(user)
        max_allowed_claim = get_max_custom_claim_limit(user.get("user_id"))
        base_ms = sp_coins if sp_coins > 0 else 150000
        reward_coins = min(max(base_ms, user_claim_target), max_allowed_claim)
        quad_res = sp.get("result", 0)
        reward_type = sp.get("rewardType", 3)
        
        disp_p = {
            "templateId": template_id,
            "ruleId": rule_id,
            "offerId": offer_id,
            "type": type_code,
            "sessionId": sess_id
        }
        disp_res = call_gamize_api(
            "/GamificationUserService/usertransaction/activity/displayed",
            method="POST",
            partner_token=partner_token,
            json_data=disp_p
        )
        act_id = str(disp_res.get("UserTransaction", {}).get("id") or disp_res.get("id") or "") if isinstance(disp_res, dict) else ""
        
        if act_id:
            call_gamize_api(
                "/GamificationUserService/usertransaction/activity/played",
                method="POST",
                partner_token=partner_token,
                json_data={"id": act_id, "templateId": template_id, "ruleId": rule_id, "offerId": offer_id, "type": type_code}
            )
            
            won_p = {
                "id": act_id,
                "offerId": offer_id,
                "orgId": org_id,
                "ruleId": rule_id,
                "templateId": template_id,
                "type": type_code,
                "text": "win",
                "winStatus": True,
                "rewardType": reward_type,
                "voucherCode": "",
                "coins": reward_coins,
                "points": 0,
                "result": quad_res
            }
            call_gamize_api(
                "/GamificationUserService/usertransaction/activity/rewardwon",
                method="POST",
                partner_token=partner_token,
                json_data=won_p
            )
            
            l_res = api_get_loyalty_profile(user)
            coins_now, _ = _extract_loyalty_coins_and_sync(user, l_res)
            streak_days, _ = update_user_streak(
                user.get("user_id"),
                reward_coins,
                msisdn=user.get("msisdn"),
                current_coins=coins_now
            )
            
            reply = (
                "🎯 <b>7-Day Milestone Jackpot (150K)</b>\n\n"
                "<blockquote>"
                "🎉 <b>Status:</b> Claimed Successfully!\n"
                f"🎁 <b>Earned Coins:</b> <code>+{reward_coins:,} Coins</code>\n"
                f"💰 <b>Current Balance:</b> <code>{coins_now:,} Coins</code>"
                "</blockquote>\n\n"
                "✨ <b>Select:</b>"
            )
            
            # NOTIFY ADMIN OF MILESTONE CLAIM WITH FRESH USER DATA
            fresh_u = get_user(user.get("user_id")) or user
            notify_admin_claim(fresh_u, "150,000 Coins Milestone Jackpot", reward_coins, coins_now, streak_days)
        else:
            reply = "⚠️ Failed to create milestone activity ID."
    else:
        l_res = api_get_loyalty_profile(user)
        coins_now, _ = _extract_loyalty_coins_and_sync(user, l_res)
        
        reply = (
            "🎯 <b>7-Day Milestone Jackpot (150K)</b>\n\n"
            "<blockquote>"
            "📌 <b>Status:</b> Already Claimed for This Cycle!\n"
            f"💰 <b>Current Balance:</b> <code>{coins_now:,} Coins</code>"
            "</blockquote>\n\n"
            "✨ <b>Select:</b>"
        )
    bot.edit_message_text(reply, chat_id, message_id, reply_markup=markup)

def show_coin_balance_view(chat_id, user, message_id=None):
    me_res = api_get_me(user)
    loyalty_res = api_get_loyalty_profile(user)
    
    if is_auth_error(me_res) or is_auth_error(loyalty_res):
        send_session_expired(chat_id, message_id)
        return
        
    mobile_bal = 0.0
    data_bal = 0.0
    voice_bal = 0
    sms_bal = 0
    pkg_name = "Ryze Prepaid"
    exp_date = ""
    
    if me_res.get("status") == "success" and "data" in me_res:
        d = me_res["data"]
        profile = d.get("profile", {})
        pkg_name = profile.get("package_name") or "Ryze Prepaid"
        balance_info = d.get("balance_info", {})
        rem_bal = balance_info.get("remaining_balance", {})
        
        try:
            mobile_bal = float(rem_bal.get("mobile_balance") or 0.0)
        except Exception:
            mobile_bal = 0.0
            
        try:
            data_bal = float(rem_bal.get("data_balance") or 0.0)
        except Exception:
            data_bal = 0.0
            
        try:
            voice_bal = int(rem_bal.get("voice_balance") or 0)
        except Exception:
            voice_bal = 0
            
        try:
            sms_bal = int(rem_bal.get("sms_balance") or 0)
        except Exception:
            sms_bal = 0
            
        exp_date = (
            balance_info.get("expire_date")
            or balance_info.get("expiry_date")
            or profile.get("expire_date")
            or profile.get("expiry_date")
            or ""
        )
        
    if data_bal >= 1024:
        gb_bal = data_bal / 1024.0
        data_str = f"<b>{data_bal:,.1f} MB</b> (<code>{gb_bal:.2f} GB</code>)"
    else:
        data_str = f"<b>{data_bal:,.1f} MB</b>"
        
    coins, slab = _extract_loyalty_coins_and_sync(user, loyalty_res)
        
    claim_times = user.get("claim_times") or "00:00,12:00"
    times_list = [t.strip() for t in claim_times.split(",") if t.strip()]
    t1 = times_list[0] if len(times_list) > 0 else "00:00"
    t2 = times_list[1] if len(times_list) > 1 else "12:00"
    
    last_run = user.get("last_auto_claim") or "Not run automatically yet"
    if "," in str(last_run):
        last_run = str(last_run).split(",")[-1]
        
    reply = (
        "📊 <b>Account Balance & Usage</b>\n\n"
        f"📱 <b>SIM:</b> <code>{user.get('msisdn', 'N/A')}</code> <i>({pkg_name})</i>\n\n"
        f"<blockquote>"
        f"💰 <b>Main Balance:</b> <code>{mobile_bal:.2f} BDT</code>\n"
        f"🌐 <b>Internet Data:</b> {data_str}\n"
        f"📞 <b>Voice Minutes:</b> <code>{voice_bal} Mins</code>\n"
        f"🪙 <b>Ryze Coins:</b> <code>{coins:,}</code> <i>({slab})</i>\n"
        f"🔥 <b>Daily Streak:</b> <code>{user.get('streak_days', 0)} Days</code>\n"
        f"⏰ <b>Auto-Claim:</b> Active <i>({t1} & {t2} BST)</i>"
    )
    if exp_date:
        reply += f"\n⏳ <b>Validity:</b> <code>{exp_date}</code>"
    reply += (
        f"</blockquote>\n\n"
        "✨ <b>Select:</b>"
    )
    markup = InlineKeyboardMarkup()
    markup.row(
        InlineKeyboardButton("🎁 Claim Daily Coins", callback_data="claim_daily_coins", style="success"),
        InlineKeyboardButton("⚡ Exchange MB Store", callback_data="coins_buy_menu", style="primary")
    )
    markup.row(
        InlineKeyboardButton("🔄 Refresh Balance", callback_data="my_balance", style="primary"),
        InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu", style="primary"),
        InlineKeyboardButton("❌ Close", callback_data="close_message", style="danger")
    )
    if message_id:
        try:
            bot.edit_message_text(reply, chat_id, message_id, reply_markup=markup)
            return
        except Exception:
            pass
    bot.send_message(chat_id, reply, reply_markup=markup)

@bot.message_handler(commands=["streak"])
def cmd_streak(message):
    user_id = message.from_user.id
    user = get_user(user_id)
    if not user or not user.get("access_token"):
        send_login_required(message.chat.id)
        return
    show_streak_view(message.chat.id, user)

@bot.message_handler(commands=["autoclaim"])
def cmd_autoclaim(message):
    user_id = message.from_user.id
    user = get_user(user_id)
    if not user or not user.get("access_token"):
        send_login_required(message.chat.id)
        return
    show_autoclaim_view(message.chat.id, user)

@bot.message_handler(commands=["claim150k"])
def cmd_claim150k(message):
    user_id = message.from_user.id
    user = get_user(user_id)
    if not user or not user.get("access_token"):
        send_login_required(message.chat.id)
        return
    status_msg = bot.send_message(
        message.chat.id,
        "🎯 <b>Checking 7-Day Milestone Jackpot Wheel (150K Coins)...</b>\n<i>Please wait a few moments...</i>"
    )
    handle_milestone_claim(message.chat.id, status_msg.message_id, user)

@bot.message_handler(commands=["coins"])
def cmd_coins(message):
    user_id = message.from_user.id
    user = get_user(user_id)
    if not user or not user.get("access_token"):
        send_login_required(message.chat.id)
        return
    loyalty_res = api_get_loyalty_profile(user)
    if is_auth_error(loyalty_res):
        send_session_expired(message.chat.id)
        return
    coins, slab = _extract_loyalty_coins_and_sync(user, loyalty_res)
        
    markup = InlineKeyboardMarkup()
    markup.row(
        InlineKeyboardButton("🎁 Claim Daily Coins", callback_data="claim_daily_coins", style="success"),
        InlineKeyboardButton("🎯 150K Jackpot Wheel", callback_data="claim_milestone_150k", style="success")
    )
    markup.row(
        InlineKeyboardButton("⚡ Exchange MB Store", callback_data="coins_buy_menu", style="primary"),
        InlineKeyboardButton("📊 Balance & Usage", callback_data="my_balance", style="primary")
    )
    markup.row(
        InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu", style="primary"),
        InlineKeyboardButton("❌ Close", callback_data="close_message", style="danger")
    )
    text = (
        "💎 <b>𝐏𝐑𝐈𝐌𝐄 𝐑𝐘𝐙𝐄 𝐁𝐎𝐓</b> 💎\n"
        "❖━━━━━━━━━━━━━━━━━━━━❖\n\n"
        "<blockquote>"
        f"🪙 <b>Ryze Coins Balance:</b> <code>{coins:,}</code> Coins\n"
        f"🏆 <b>Loyalty Tier:</b> <code>{slab}</code>"
        "</blockquote>\n\n"
        "✨ <b>Select:</b>"
    )
    bot.send_message(message.chat.id, text, reply_markup=markup, reply_to_message_id=message.message_id)

COIN_PACK_CATALOG = [
    ("103", "COINRYZEMB_103", 339000.0, "100 MB", "7 Days"),
    ("102", "COINRYZE1GB_102", 839000.0, "1 GB", "3 Days"),
    ("105", "COINRYZE2GB_105", 1182000.0, "2 GB", "3 Days"),
    ("106", "COINRYZE5GB_106", 1524000.0, "5 GB", "3 Days"),
]
COIN_PACK_MAP = {
    pid: (code, price, f"{size} ({int(price):,} Coins - {validity})")
    for pid, code, price, size, validity in COIN_PACK_CATALOG
}

def build_coin_store_markup():
    markup = InlineKeyboardMarkup()
    for pid, _, price, size, validity in COIN_PACK_CATALOG:
        markup.row(InlineKeyboardButton(
            f"⚡ Buy {size} ({int(price):,} Coins - {validity})",
            callback_data=f"buy_coin_{pid}",
            style="primary"
        ))
    markup.row(InlineKeyboardButton("⬅️ Main Menu", callback_data="main_menu", style="primary"))
    return markup

def _extract_api_message(res, default="No response received."):
    if not isinstance(res, dict):
        return default
    if res.get("message"):
        return str(res["message"])
    err = res.get("error")
    if isinstance(err, dict):
        desc = err.get("description") or err.get("message")
        if desc:
            return str(desc)
    elif err:
        return str(err)
    if res.get("text"):
        return str(res["text"])[:200]
    if res.get("status_code"):
        return f"HTTP {res['status_code']}"
    return default

@bot.message_handler(commands=["buy"])
def cmd_buy(message):
    user_id = message.from_user.id
    user = get_user(user_id)
    if not user or not user.get("access_token"):
        send_login_required(message.chat.id)
        return
    loyalty_res = api_get_loyalty_profile(user)
    if is_auth_error(loyalty_res):
        send_session_expired(message.chat.id)
        return
    coins, _ = _extract_loyalty_coins_and_sync(user, loyalty_res)
    text = (
        "💎 <b>𝐏𝐑𝐈𝐌𝐄 𝐑𝐘𝐙𝐄 𝐁𝐎𝐓</b> 💎\n"
        "❖━━━━━━━━━━━━━━━━━━━━❖\n\n"
        "<blockquote>"
        "⚡ <b>Exchange Coins for Free MB</b>\n\n"
        f"💰 <b>Available Coins:</b> <code>{coins:,}</code> Coins"
        "</blockquote>\n\n"
        "✨ <b>Select Package:</b>"
    )
    bot.send_message(message.chat.id, text, reply_markup=build_coin_store_markup(), reply_to_message_id=message.message_id)

@bot.message_handler(commands=["claim"])
def cmd_claim(message):
    user_id = message.from_user.id
    user = get_user(user_id)
    if not user or not user.get("access_token"):
        send_login_required(message.chat.id)
        return
    rec = get_daily_claim_record(user.get("msisdn")) if is_daily_lock_enabled() else None
    if rec:
        reply, markup = _build_already_claimed_reply(user, rec)
        bot.send_message(message.chat.id, reply, reply_markup=markup)
        return
    check_l = api_get_loyalty_profile(user)
    if is_auth_error(check_l):
        send_session_expired(message.chat.id)
        return
    coins_before = None
    if check_l.get("status") == "success" and isinstance(check_l.get("data"), dict):
        raw_before = check_l["data"].get("available_point")
        if raw_before is not None:
            coins_before = _safe_int(raw_before, None)
    status_msg = bot.send_message(
        message.chat.id,
        "⏳ <b>Checking daily check-in, streak & spin rewards...</b>\n<i>Please wait a few seconds...</i>"
    )
    logs, total_gained, current_coins, auth_failed = _process_full_coin_claim_detailed(user, coins_before=coins_before)
    if auth_failed:
        invalidate_expired_session(user, notify_user=False, notify_admin=True)
        send_session_expired(message.chat.id, status_msg.message_id)
        return
    streak_days, total_claimed = update_user_streak(
        user_id,
        total_gained,
        msisdn=user.get("msisdn"),
        current_coins=current_coins
    )
    
    markup = InlineKeyboardMarkup()
    markup.row(
        InlineKeyboardButton("📊 Balance & Usage", callback_data="my_balance", style="primary"),
        InlineKeyboardButton("⚡ Exchange MB Store", callback_data="coins_buy_menu", style="primary")
    )
    markup.row(
        InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu", style="primary"),
        InlineKeyboardButton("❌ Close", callback_data="close_message", style="danger")
    )
    summary_lines = "\n".join(logs) if logs else "• ✅ All rewards were already collected."
    reply = (
        "🎉 <b>Daily Rewards Claimed</b>\n\n"
        f"<blockquote>"
        f"🔥 <b>Current Streak:</b> <b>{streak_days} Days</b>\n"
        f"🏆 <b>Bot Lifetime:</b> <code>{total_claimed:,} Coins</code>\n"
        f"{summary_lines}\n"
        f"🎉 <b>Earned:</b> <code>+{total_gained:,} Coins</code>\n"
        f"💰 <b>Total Balance:</b> <code>{current_coins:,} Coins</code>"
        f"</blockquote>"
    )
    bot.edit_message_text(reply, message.chat.id, status_msg.message_id, reply_markup=markup)
    fresh_user = get_user(user_id) or user
    notify_admin_claim(fresh_user, "Slash Command /claim", total_gained, current_coins, streak_days, message.from_user)

@bot.message_handler(commands=["balance", "data", "minute"])
def cmd_balance(message):
    user_id = message.from_user.id
    user = get_user(user_id)
    if not user or not user.get("access_token"):
        send_login_required(message.chat.id)
        return
    show_coin_balance_view(message.chat.id, user)

@bot.message_handler(commands=["start"])
def cmd_start(message):
    user_id = message.from_user.id
    if not is_admin(user_id) and not check_user_access(message):
        return
    with active_main_menus_lock:
        active_menu = active_main_menus.get(user_id)
    if active_menu:
        # Auto-close the previous menu instead of asking the user to close it
        try:
            bot.delete_message(active_menu[0], active_menu[1])
        except Exception:
            pass
        with active_main_menus_lock:
            if active_main_menus.get(user_id) == active_menu:
                active_main_menus.pop(user_id, None)
    gate = get_channels_gate(user_id)
    if gate:
        bot.send_message(message.chat.id, gate[0], reply_markup=gate[1])
        return
    save_user(
        user_id,
        state=None,
        first_name=message.from_user.first_name,
        username=message.from_user.username
    )
    user = get_user(user_id)
    text = build_main_menu_text(user)
    sent_menu = bot.send_message(message.chat.id, text, reply_markup=build_main_menu(user), reply_to_message_id=message.message_id)
    with active_main_menus_lock:
        active_main_menus[user_id] = (sent_menu.chat.id, sent_menu.message_id)

@bot.message_handler(commands=["sims"])
def cmd_sims(message):
    user_id = message.from_user.id
    if not is_admin(user_id) and not check_user_access(message):
        return
    user = get_user(user_id)
    if not user:
        send_login_required(message.chat.id)
        return
    show_my_sims_view(message.chat.id, user)

# ================= ADMIN COMMANDS & CONTROLS =================
@bot.message_handler(commands=["admin"])
def cmd_admin_hub(message):
    if not is_admin(message.from_user.id):
        bot.send_message(message.chat.id, "⛔ <i>This command is restricted to the bot administrator.</i>")
        return
    render_admin_dashboard(message.chat.id, None)

@bot.message_handler(commands=["whitelist"])
def cmd_whitelist(message):
    if not is_admin(message.from_user.id):
        return
    parts = message.text.strip().split()
    if len(parts) >= 3 and parts[1].lower() == "add":
        target = parts[2]
        add_to_whitelist(target, added_by=message.from_user.id)
        bot.send_message(message.chat.id, f"✅ Added <code>{target}</code> to authorized whitelist!")
        return
    elif len(parts) >= 3 and parts[1].lower() in ["remove", "del", "delete"]:
        target = parts[2]
        remove_from_whitelist(target)
        bot.send_message(message.chat.id, f"🗑️ Removed <code>{target}</code> from whitelist!")
        return
    elif len(parts) >= 2 and parts[1].lower() in ["list", "show"]:
        render_whitelist_menu(message.chat.id, None)
        return

    bot.send_message(
        message.chat.id,
        "👥 <b>Whitelist Command Usage:</b>\n\n"
        "• <code>/whitelist add &lt;user_id or @username&gt;</code>\n"
        "• <code>/whitelist remove &lt;user_id or @username&gt;</code>\n"
        "• <code>/whitelist list</code>"
    )

@bot.message_handler(commands=["pause"])
def cmd_pause(message):
    if not is_admin(message.from_user.id):
        return
    parts = message.text.strip().split()
    if len(parts) > 1:
        arg = parts[1].lower()
        if arg in ["on", "enable", "1", "yes", "pause"]:
            set_setting("bot_access_mode", "paused")
            bot.send_message(message.chat.id, "⏸️ <b>Bot is now PAUSED for everyone except Admin & Whitelist.</b>\n<i>Daily auto-claim daemon will continue unaffected!</i>")
            return
        elif arg in ["off", "disable", "0", "no", "unpause", "resume"]:
            set_setting("bot_access_mode", "public")
            bot.send_message(message.chat.id, "▶️ <b>Bot is now RESUMED (Public for everyone).</b>")
            return
    cur = get_setting("bot_access_mode", "public")
    new_mode = "public" if cur == "paused" else "paused"
    set_setting("bot_access_mode", new_mode)
    msg = "▶️ <b>Bot is now RESUMED (Public for everyone).</b>" if new_mode == "public" else "⏸️ <b>Bot is now PAUSED for everyone except Admin & Whitelist.</b>\n<i>Daily auto-claim daemon will continue unaffected!</i>"
    bot.send_message(message.chat.id, msg)

@bot.message_handler(commands=["setpausemsg"])
def cmd_set_pause_msg(message):
    if not is_admin(message.from_user.id):
        return
    parts = message.text.strip().split(maxsplit=1)
    if len(parts) > 1 and parts[1].strip():
        new_msg = parts[1].strip()
        set_setting("pause_custom_message", new_msg)
        bot.send_message(
            message.chat.id,
            f"✅ <b>Custom Pause Notice Updated!</b>\n\n"
            f"Users clicking /start while paused will see:\n\n{new_msg}"
        )
    else:
        save_user(message.from_user.id, state="AWAIT_PAUSE_MSG_INPUT")
        bot.send_message(
            message.chat.id,
            "📝 <b>Please send your custom pause message in chat:</b>\n"
            "<i>(Supports HTML formatting like bold, italic, links. Send /cancel to abort.)</i>"
        )

@bot.message_handler(commands=["broadcast"])
def cmd_broadcast(message):
    if not is_admin(message.from_user.id):
        return
    parts = message.text.strip().split(maxsplit=1)
    if len(parts) > 1 and parts[1].strip():
        b_msg = parts[1].strip()
        bot.send_message(message.chat.id, "📢 <b>Broadcasting message to all subscribers...</b>")
        def do_broadcast():
            all_u = get_all_users()
            sent = 0
            failed = 0
            for target_u in all_u:
                tid = target_u.get("user_id")
                if not tid:
                    continue
                try:
                    bot.send_message(tid, f"📢 <b>Announcement from Admin:</b>\n\n{b_msg}")
                    sent += 1
                    time.sleep(0.05)
                except Exception:
                    failed += 1
            report = (
                f"📢 <b>Broadcast Complete!</b>\n\n"
                f"• Delivered: <b>{sent} Subscribers</b>\n"
                f"• Failed/Blocked: <b>{failed} Subscribers</b>\n"
                f"• Total Audience: <b>{len(all_u)} Subscribers</b>"
            )
            bot.send_message(message.chat.id, report)
        threading.Thread(target=do_broadcast, daemon=True).start()
    else:
        save_user(message.from_user.id, state="AWAIT_BROADCAST_INPUT")
        users_count = len(get_all_users())
        bot.send_message(
            message.chat.id,
            f"📢 <b>Broadcast Announcement</b>\n\n"
            f"Will be delivered to <b>{users_count} registered subscribers</b>.\n"
            f"👉 Send your announcement message below (or send /cancel to abort):"
        )

@bot.message_handler(commands=["setclaimtime"])
def cmd_set_claim_time(message):
    if not is_admin(message.from_user.id):
        return
    parts = message.text.strip().split()
    if len(parts) > 1 and re.match(r"^(?:[01]\d|2[0-3]):[0-5]\d$", parts[1]):
        t_val = parts[1]
        set_setting("auto_claim_time", t_val)
        bot.send_message(message.chat.id, f"🕒 <b>Daily Auto-Claim Schedule updated to {t_val} BST!</b>")
    else:
        render_claim_time_menu(message.chat.id, None)

@bot.message_handler(commands=["setsimlimit"])
def cmd_set_sim_limit(message):
    if not is_admin(message.from_user.id):
        return
    parts = message.text.strip().split()
    if len(parts) > 1:
        arg = parts[1].lower()
        if arg in ["unlimited", "none", "inf", "0"]:
            set_setting("max_sim_limit", "0")
            bot.send_message(message.chat.id, "✅ <b>User SIM capacity set to: UNLIMITED</b>")
            return
        elif arg.isdigit():
            val = str(min(int(arg), 100))
            set_setting("max_sim_limit", val)
            bot.send_message(message.chat.id, f"✅ <b>User SIM capacity set to: {val} SIMs max</b>")
            return
    render_sim_limit_menu(message.chat.id, None)

@bot.message_handler(commands=["alerts"])
def cmd_toggle_alerts(message):
    if not is_admin(message.from_user.id):
        return
    cur = get_setting("admin_alerts_enabled", "1")
    new_val = "0" if cur == "1" else "1"
    set_setting("admin_alerts_enabled", new_val)
    disp = "MUTED 🔕 (Quiet mode)" if new_val == "0" else "ACTIVE 🔔 (Instant notifications)"
    bot.send_message(message.chat.id, f"🔔 <b>Admin Real-Time Alerts:</b> <code>{disp}</code>")

@bot.message_handler(commands=["telemetry"])
def cmd_telemetry(message):
    if not is_admin(message.from_user.id):
        return
    show_telemetry_view(message.chat.id, None, page=0)

@bot.message_handler(commands=["claimall"])
def cmd_claimall(message):
    if not is_admin(message.from_user.id):
        return
    status_msg = bot.send_message(message.chat.id, "⚡ <b>Starting Auto-Claim batch for all logged-in users...</b>\n<i>Execution report will be delivered once complete.</i>")
    threading.Thread(target=execute_claim_all_users, args=(status_msg.message_id,), daemon=True).start()

@bot.message_handler(commands=["backup"])
def cmd_backup(message):
    if not is_admin(message.from_user.id):
        return
    checkpoint_db()
    trigger_cloud_backup_async()
    users = get_all_logged_in_users()
    total_users = len(get_all_users())
    storage_line = f"☁️ <b>Gist ID:</b> <code>{GIST_ID}</code>\n" if GIST_ID else f"💾 <b>Persistent Volume:</b> <code>{DATA_DIR}</code>\n"
    status_text = (
        "📦 <b>Database & Storage Backup</b>\n\n"
        "<blockquote>"
        f"👥 <b>Total Users in DB:</b> <code>{total_users}</code>\n"
        f"⚡ <b>Active Logged-in Sessions:</b> <code>{len(users)}</code>\n"
        f"{storage_line}"
        f"📅 <b>Timestamp:</b> <code>{datetime.now(BST).strftime('%Y-%m-%d %I:%M:%S %p')} BST</code>"
        f"</blockquote>"
    )
    bot.send_message(message.chat.id, status_text)
    if os.path.exists(BACKUP_FILE):
        with open(BACKUP_FILE, "rb") as f:
            bot.send_document(message.chat.id, f, caption="users_backup.json")
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "rb") as f:
            bot.send_document(message.chat.id, f, caption="ryze_users.db")

@bot.message_handler(commands=["about"])
def cmd_about(message):
    show_about_view(message.chat.id, None)

@bot.message_handler(commands=["cancel"])
def cmd_cancel(message):
    user_id = message.from_user.id
    save_user(user_id, state=None)
    user = get_user(user_id)
    bot.send_message(message.chat.id, "❌ <i>Action cancelled.</i>", reply_markup=build_main_menu(user))

@bot.callback_query_handler(func=lambda call: True)
def handle_callbacks(call):
    user_id = call.from_user.id
    user = get_user(user_id)
    data = call.data
    
    if data == "noop":
        bot.answer_callback_query(call.id, "✅ Already active!")
        return

    if data == "check_pause_status":
        mode = get_setting("bot_access_mode", "public")
        if mode == "public" or is_admin(user_id) or is_whitelisted(user_id, call.from_user.username):
            bot.answer_callback_query(call.id, "✅ Bot is ONLINE! Opening menu...")
            user = get_user(user_id)
            try:
                bot.edit_message_text(build_main_menu_text(user), call.message.chat.id, call.message.message_id, reply_markup=build_main_menu(user))
            except Exception:
                bot.send_message(call.message.chat.id, build_main_menu_text(user), reply_markup=build_main_menu(user))
        else:
            bot.answer_callback_query(call.id, "⏸️ Still in maintenance mode.", show_alert=True)
        return

    if data == "close_main_menu":
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        with active_main_menus_lock:
            if active_main_menus.get(user_id) == (call.message.chat.id, call.message.message_id):
                active_main_menus.pop(user_id, None)
        bot.answer_callback_query(call.id, "Menu closed")
        return

    if data == "close_message":
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            try:
                bot.answer_callback_query(call.id, "Closed")
            except Exception:
                pass
        return

    elif data == "main_menu":
        save_user(user_id, state=None)
        gate = get_channels_gate(user_id)
        if gate:
            try:
                bot.edit_message_text(gate[0], call.message.chat.id, call.message.message_id, reply_markup=gate[1])
            except Exception:
                bot.send_message(call.message.chat.id, gate[0], reply_markup=gate[1])
            return
        user = get_user(user_id)
        text = build_main_menu_text(user)
        try:
            bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=build_main_menu(user))
        except Exception:
            bot.send_message(call.message.chat.id, text, reply_markup=build_main_menu(user))

    elif data == "verify_channels":
        channels = get_required_channels()
        all_joined, details = check_required_channels(user_id)
        if all_joined or not channels:
            bot.answer_callback_query(call.id, "✅ Thanks for joining! Opening the bot...")
            user = get_user(user_id)
            text = build_main_menu_text(user)
            try:
                bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=build_main_menu(user))
            except Exception:
                bot.send_message(call.message.chat.id, text, reply_markup=build_main_menu(user))
        else:
            missing = [t for _, t, joined in details if not joined]
            bot.answer_callback_query(call.id, "❌ Join all channels first: " + ", ".join(missing), show_alert=True)
            gate = get_channels_gate(user_id)
            if gate:
                try:
                    bot.edit_message_text(gate[0], call.message.chat.id, call.message.message_id, reply_markup=gate[1])
                except Exception:
                    pass

    elif data == "admin_hub":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Unauthorized", show_alert=True)
            return
        bot.answer_callback_query(call.id, "Opening Admin Control Hub...")
        render_admin_dashboard(call.message.chat.id, call.message.message_id)

    elif data == "custom_claim_menu":
        if not user or not user.get("access_token"):
            bot.answer_callback_query(call.id, "Please log in first!", show_alert=True)
            send_login_required(call.message.chat.id, call.message.message_id)
            return
        bot.answer_callback_query(call.id)
        show_custom_claim_menu(call.message.chat.id, user, call.message.message_id)

    elif data.startswith("set_custom_claim_"):
        if not user or not user.get("access_token"):
            bot.answer_callback_query(call.id, "Please log in first!", show_alert=True)
            return
        try:
            amt = int(data.replace("set_custom_claim_", ""))
        except Exception:
            amt = MIN_CUSTOM_CLAIM
        max_lim = get_max_custom_claim_limit(user_id)
        amt = max(MIN_CUSTOM_CLAIM, min(amt, max_lim))
        save_user(user_id, custom_claim_amount=amt, state=None)
        user = get_user(user_id)
        bot.answer_callback_query(call.id, f"✅ Daily claim set to {format_coin_short(amt)} ({amt:,} Coins)!", show_alert=True)
        show_custom_claim_menu(call.message.chat.id, user, call.message.message_id)

    elif data == "reset_custom_claim_amount":
        if not user or not user.get("access_token"):
            bot.answer_callback_query(call.id, "Please log in first!", show_alert=True)
            return
        save_user(user_id, custom_claim_amount=MIN_CUSTOM_CLAIM, state=None)
        user = get_user(user_id)
        bot.answer_callback_query(call.id, "🔄 Reset to default 1.5M (1,500,000 Coins/day)!", show_alert=True)
        show_custom_claim_menu(call.message.chat.id, user, call.message.message_id)

    elif data == "prompt_custom_claim_amount":
        if not user or not user.get("access_token"):
            bot.answer_callback_query(call.id, "Please log in first!", show_alert=True)
            return
        max_lim = get_max_custom_claim_limit(user_id)
        save_user(user_id, state="WAITING_CUSTOM_CLAIM_AMOUNT")
        markup = InlineKeyboardMarkup()
        markup.row(InlineKeyboardButton("❌ Cancel", callback_data="custom_claim_menu", style="danger"))
        bot.edit_message_text(
            "✍️ <b>Enter Custom Daily Claim Amount</b>\n\n"
            f"<blockquote>Minimum total is <b>{MIN_CUSTOM_CLAIM:,}/day</b> (1.5M).\n"
            f"Maximum allowed is <b>{max_lim:,}/day</b> ({format_coin_short(max_lim)}).\n"
            "Higher amounts are at your own risk.</blockquote>\n\n"
            "Type an amount (examples: <code>50M</code>, <code>500M</code>, <code>1B</code>, <code>5B</code>, or <code>5000000000</code>):",
            call.message.chat.id,
            call.message.message_id,
            reply_markup=markup
        )

    elif data == "show_about":
        bot.answer_callback_query(call.id)
        show_about_view(call.message.chat.id, call.message.message_id)

    elif data == "admin_channels_menu":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Unauthorized", show_alert=True)
            return
        render_channel_manager_menu(call.message.chat.id, call.message.message_id)

    elif data == "admin_ch_toggle_gate":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Unauthorized", show_alert=True)
            return
        new_val = "0" if is_channel_gate_enabled() else "1"
        set_setting("channel_gate_enabled", new_val)
        bot.answer_callback_query(call.id, f"Channel Gate {'ENABLED' if new_val == '1' else 'DISABLED'}!", show_alert=True)
        render_channel_manager_menu(call.message.chat.id, call.message.message_id)

    elif data == "admin_ch_add":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Unauthorized", show_alert=True)
            return
        save_user(user_id, state="AWAIT_CH_ADD")
        bot.edit_message_text(
            "➕ <b>Add Required Channel</b>\n\n"
            "Send the channel username or link (optional title separated by <code>|</code>):\n"
            "<i>Examples:</i>\n"
            "• <code>@primemonir22 | PRIME MONIR Official</code>\n"
            "• <code>https://t.me/primemonir22</code>\n\n"
            "<i>(Type /cancel to abort)</i>",
            call.message.chat.id,
            call.message.message_id
        )

    elif data == "admin_ch_remove":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Unauthorized", show_alert=True)
            return
        save_user(user_id, state="AWAIT_CH_REMOVE")
        bot.edit_message_text(
            "➖ <b>Remove Required Channel</b>\n\n"
            "Send the channel username or link to remove (e.g. <code>@primemonir22</code>):\n\n"
            "<i>(Type /cancel to abort)</i>",
            call.message.chat.id,
            call.message.message_id
        )

    elif data == "admin_branding_menu":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Unauthorized", show_alert=True)
            return
        render_branding_menu(call.message.chat.id, call.message.message_id)

    elif data == "admin_edit_brand_name":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Unauthorized", show_alert=True)
            return
        save_user(user_id, state="AWAIT_BRAND_NAME")
        bot.edit_message_text(
            "✏️ <b>Edit Bot Display Title</b>\n\n"
            "Send the new title to display on all bot menus (Type /cancel to abort):",
            call.message.chat.id,
            call.message.message_id
        )

    elif data == "admin_edit_tagline":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Unauthorized", show_alert=True)
            return
        save_user(user_id, state="AWAIT_TAGLINE")
        bot.edit_message_text(
            "✨ <b>Edit Welcome Tagline</b>\n\n"
            "Send the new subtitle/tagline shown under the header (Type /cancel to abort):",
            call.message.chat.id,
            call.message.message_id
        )

    elif data == "admin_edit_support_url":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Unauthorized", show_alert=True)
            return
        save_user(user_id, state="AWAIT_SUPPORT_URL")
        bot.edit_message_text(
            "🔗 <b>Edit Channel / Support URL</b>\n\n"
            "Send the full Telegram link (e.g. <code>https://t.me/primemonir22</code>). Type /cancel to abort:",
            call.message.chat.id,
            call.message.message_id
        )

    elif data == "admin_replay_menu":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Unauthorized", show_alert=True)
            return
        render_admin_replay_menu(call.message.chat.id, call.message.message_id)

    elif data == "admin_toggle_daily_lock":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Unauthorized", show_alert=True)
            return
        new_val = "0" if is_daily_lock_enabled() else "1"
        set_setting("daily_lock_enabled", new_val)
        bot.answer_callback_query(call.id, f"Daily Lock {'ENABLED' if new_val == '1' else 'DISABLED (Unlimited)'}!", show_alert=True)
        render_admin_replay_menu(call.message.chat.id, call.message.message_id)

    elif data.startswith("admin_set_replay_"):
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Unauthorized", show_alert=True)
            return
        try:
            r_val = max(1, min(int(data.replace("admin_set_replay_", "")), 10))
        except Exception:
            r_val = 1
        set_setting("rewardwon_replay_count", str(r_val))
        bot.answer_callback_query(call.id, f"✅ Replay count set to {r_val}x!", show_alert=True)
        render_admin_replay_menu(call.message.chat.id, call.message.message_id)

    elif data == "admin_claim_limit_menu":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Unauthorized", show_alert=True)
            return
        render_admin_claim_limit_menu(call.message.chat.id, call.message.message_id)

    elif data.startswith("admin_set_claim_lim_"):
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Unauthorized", show_alert=True)
            return
        val_str = data.replace("admin_set_claim_lim_", "")
        if val_str == "custom":
            save_user(user_id, state="AWAIT_ADMIN_MAX_CLAIM_LIMIT")
            bot.edit_message_text(
                "🎯 <b>Set Max Custom Claim Limit</b>\n\n"
                f"Type the maximum daily claim amount allowed for users (from <code>1.5M</code> up to <code>5B</code> / <code>{MAX_CUSTOM_CLAIM:,}</code>):\n\n"
                "<i>(Type /cancel to abort)</i>",
                call.message.chat.id,
                call.message.message_id
            )
        else:
            parsed = parse_coin_amount(val_str) or MAX_CUSTOM_CLAIM
            clamped = max(MIN_CUSTOM_CLAIM, min(parsed, MAX_CUSTOM_CLAIM))
            set_setting("max_custom_claim_limit", str(clamped))
            bot.answer_callback_query(call.id, f"✅ Max custom claim limit set to {format_coin_short(clamped)} ({clamped:,})!", show_alert=True)
            render_admin_dashboard(call.message.chat.id, call.message.message_id)

    elif data == "admin_set_sim_limit_menu":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Unauthorized", show_alert=True)
            return
        render_sim_limit_menu(call.message.chat.id, call.message.message_id)

    elif data.startswith("set_sim_lim_"):
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Unauthorized", show_alert=True)
            return
        val_str = data.replace("set_sim_lim_", "")
        if val_str == "custom":
            save_user(user_id, state="AWAIT_CUSTOM_SIM_LIMIT")
            bot.edit_message_text(
                "📱 <b>Set Custom User SIM Limit</b>\n\n"
                "Please type the maximum number of SIMs per regular user (e.g. <code>5</code>, <code>8</code>, or <code>unlimited</code>):\n\n"
                "<i>(Type /cancel to abort)</i>",
                call.message.chat.id,
                call.message.message_id
            )
        else:
            set_setting("max_sim_limit", val_str)
            disp = f"{val_str} SIMs" if val_str != "0" else "Unlimited"
            bot.answer_callback_query(call.id, f"User SIM capacity set to: {disp}!", show_alert=True)
            render_admin_dashboard(call.message.chat.id, call.message.message_id)

    elif data == "btn_my_sims":
        bot.answer_callback_query(call.id, "Opening SIM Manager...")
        user = get_user(user_id)
        if not user:
            send_login_required(call.message.chat.id)
            return
        show_my_sims_view(call.message.chat.id, user, call.message.message_id)

    elif data.startswith("switch_sim_"):
        target_sim = data.replace("switch_sim_", "")
        if switch_active_sim(user_id, target_sim):
            bot.answer_callback_query(call.id, f"✅ Switched to {target_sim}!", show_alert=True)
            user = get_user(user_id)
            show_my_sims_view(call.message.chat.id, user, call.message.message_id)
        else:
            bot.answer_callback_query(call.id, "Failed to switch SIM", show_alert=True)

    elif data.startswith("del_sim_"):
        target_sim = data.replace("del_sim_", "")
        delete_sim_account(user_id, target_sim)
        bot.answer_callback_query(call.id, f"🗑️ Removed {target_sim}", show_alert=True)
        user = get_user(user_id)
        notify_admin_logout(user or {"user_id": user_id}, call.from_user, action=f"Deleted SIM {target_sim}", msisdn=target_sim)
        show_my_sims_view(call.message.chat.id, user, call.message.message_id)

    elif data == "btn_add_sim":
        sims = get_user_sims(user_id)
        max_sims = get_max_sim_limit()
        if not is_admin(user_id) and max_sims > 0 and len(sims) >= max_sims:
            bot.answer_callback_query(call.id, f"⚠️ SIM Limit Reached ({max_sims} Max)", show_alert=True)
            return
        save_user(user_id, state="WAITING_MSISDN")
        markup = InlineKeyboardMarkup()
        markup.row(
            InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu", style="primary"),
            InlineKeyboardButton("❌ Cancel", callback_data="main_menu", style="danger")
        )
        text = (
            "📱 <b>Add Another Ryze SIM Card</b>\n\n"
            "Please enter the 11-digit Banglalink Ryze number to add:\n"
            "<i>(Example: <code>019xxxxxxxx</code> or <code>014xxxxxxxx</code>)</i>"
        )
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=markup)

    elif data == "btn_claim_all_my_sims":
        sims = get_user_sims(user_id)
        if not sims:
            bot.answer_callback_query(call.id, "No connected SIM cards! Please login.", show_alert=True)
            return
        bot.answer_callback_query(call.id, "⚡ Claiming rewards for all your SIMs...")
        status_msg = bot.send_message(call.message.chat.id, f"⏳ <b>Claiming daily rewards across {len(sims)} SIM cards...</b>")
        def run_personal_batch():
            total_gained = 0
            results = []
            for idx, s in enumerate(sims, start=1):
                try:
                    ok, logs, gained, coins_now = run_auto_claim_for_user(s, trigger_name=f"User Multi-SIM ({s['msisdn']})")
                    disp_num = f"0{s['msisdn'][-10:]}"
                    if ok and logs == ["ALREADY_CLAIMED_TODAY"]:
                        results.append(f"• <b>SIM #{idx} ({disp_num}):</b> ⏭️ Already Claimed Today")
                        continue
                    elif ok:
                        total_gained += gained
                        results.append(f"• <b>SIM #{idx} ({disp_num}):</b> +{gained:,} Coins | Bal: {coins_now:,}")
                    elif logs and logs[0] == "SESSION_EXPIRED":
                        results.append(f"• <b>SIM #{idx} ({disp_num}):</b> 🔴 Logged Out (Session Expired)")
                    else:
                        err_txt = str(logs[0])[:30] if logs else "Error"
                        results.append(f"• <b>SIM #{idx} ({disp_num}):</b> ❌ {err_txt}")
                    time.sleep(1.2)
                except Exception as e:
                    results.append(f"• <b>SIM #{idx}:</b> ❌ {str(e)[:30]}")
            
            res_text = (
                f"⚡ <b>Multi-SIM Claim Summary</b>\n"
                f"❖━━━━━━━━━━━━━━━━━━━━❖\n\n"
                + "\n".join(results) + "\n\n"
                f"🪙 <b>Total Harvested:</b> <code>+{total_gained:,} Coins</code>\n"
                f"🕒 <b>Time:</b> <code>{datetime.now(BST).strftime('%I:%M %p BST')}</code>"
            )
            markup = InlineKeyboardMarkup()
            markup.row(InlineKeyboardButton("📱 My SIMs", callback_data="btn_my_sims"), InlineKeyboardButton("🏠 Menu", callback_data="main_menu"))
            bot.edit_message_text(res_text, call.message.chat.id, status_msg.message_id, reply_markup=markup)
        threading.Thread(target=run_personal_batch, daemon=True).start()

    elif data == "my_streak":
        if not user or not user.get("access_token"):
            bot.answer_callback_query(call.id, "Please log in first!", show_alert=True)
            send_login_required(call.message.chat.id)
            return
        check_l = api_get_loyalty_profile(user)
        if is_auth_error(check_l):
            bot.answer_callback_query(call.id, "Session expired, please log in!", show_alert=True)
            send_session_expired(call.message.chat.id)
            return
        bot.answer_callback_query(call.id, "Loading streak & stats...")
        show_streak_view(call.message.chat.id, user, call.message.message_id)

    elif data == "show_help":
        markup = InlineKeyboardMarkup()
        markup.row(
            InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu", style="primary"),
            InlineKeyboardButton("❌ Close", callback_data="close_message", style="danger")
        )
        try:
            bot.edit_message_text(COMMANDS_HELP_TEXT, call.message.chat.id, call.message.message_id, reply_markup=markup)
        except Exception:
            bot.send_message(call.message.chat.id, COMMANDS_HELP_TEXT, reply_markup=markup)

    elif data == "resend_otp_now":
        if not user or not user.get("msisdn"):
            bot.answer_callback_query(call.id, "Enter your number first!", show_alert=True)
            return
        bot.answer_callback_query(call.id, "🔄 Resending OTP...")
        target_num = user["msisdn"]
        res = api_send_otp(user, target_num)
        if res.get("status") == "success" and "data" in res:
            otp_token = res["data"].get("otp_token")
            save_user(user_id, otp_token=otp_token, state="WAITING_OTP")
            markup = InlineKeyboardMarkup()
            markup.row(
                InlineKeyboardButton("🔄 Resend OTP", callback_data="resend_otp_now", style="primary"),
                InlineKeyboardButton("📱 Change Number", callback_data="start_login", style="primary")
            )
            markup.row(
                InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu", style="primary"),
                InlineKeyboardButton("❌ Cancel", callback_data="main_menu", style="danger")
            )
            try:
                bot.edit_message_text(
                    f"✅ <b>New OTP Code Sent!</b>\n\n"
                    f"📱 <b>Number:</b> <code>{target_num}</code>\n"
                    f"Please enter the <b>4 or 6-digit OTP code</b> received on your phone:",
                    call.message.chat.id,
                    call.message.message_id,
                    reply_markup=markup
                )
            except Exception:
                pass
        else:
            err_msg = res.get("message", "Please wait 2 minutes before resending OTP.")
            bot.answer_callback_query(call.id, f"⚠️ {err_msg[:150]}", show_alert=True)

    elif data == "start_login":
        save_user(user_id, state="WAITING_MSISDN")
        markup = InlineKeyboardMarkup()
        markup.row(
            InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu", style="primary"),
            InlineKeyboardButton("❌ Cancel", callback_data="main_menu", style="danger")
        )
        text = (
            "💎 <b>𝐏𝐑𝐈𝐌𝐄 𝐑𝐘𝐙𝐄 𝐁𝐎𝐓</b> 💎\n"
            "❖━━━━━━━━━━━━━━━━━━━━❖\n\n"
            "<blockquote>"
            "📱 <b>Login Ryze Account</b>\n\n"
            "Please enter your 11-digit Ryze number:\n"
            "<i>(Example: <code>019xxxxxxxx</code> or <code>014xxxxxxxx</code>)</i>"
            "</blockquote>"
        )
        bot.edit_message_text(
            text,
            call.message.chat.id,
            call.message.message_id,
            reply_markup=markup
        )

    elif data == "coins_menu":
        if not user or not user.get("access_token"):
            bot.answer_callback_query(call.id, "Please log in first!", show_alert=True)
            send_login_required(call.message.chat.id)
            return
            
        bot.answer_callback_query(call.id, "Loading coin profile...")
        loyalty_res = api_get_loyalty_profile(user)
        if is_auth_error(loyalty_res):
            send_session_expired(call.message.chat.id, call.message.message_id)
            return
            
        coins, slab = _extract_loyalty_coins_and_sync(user, loyalty_res)
            
        markup = InlineKeyboardMarkup()
        markup.row(
            InlineKeyboardButton("🎁 Claim Daily Coins", callback_data="claim_daily_coins", style="success"),
            InlineKeyboardButton("🎯 150K Jackpot Wheel", callback_data="claim_milestone_150k", style="success")
        )
        markup.row(
            InlineKeyboardButton("⚡ Exchange MB Store", callback_data="coins_buy_menu", style="primary"),
            InlineKeyboardButton("📊 Balance & Usage", callback_data="my_balance", style="primary")
        )
        markup.row(
            InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu", style="primary"),
            InlineKeyboardButton("❌ Close", callback_data="close_message", style="danger")
        )
        
        text = (
            "💎 <b>𝐏𝐑𝐈𝐌𝐄 𝐑𝐘𝐙𝐄 𝐁𝐎𝐓</b> 💎\n"
            "❖━━━━━━━━━━━━━━━━━━━━❖\n\n"
            "<blockquote>"
            f"🪙 <b>Ryze Coins Balance:</b> <code>{coins:,}</code> Coins\n"
            f"🏆 <b>Loyalty Tier:</b> <code>{slab}</code>"
            "</blockquote>\n\n"
            "✨ <b>Select:</b>"
        )
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=markup)

    elif data == "coins_buy_menu":
        if not user or not user.get("access_token"):
            bot.answer_callback_query(call.id, "Please log in first!", show_alert=True)
            if user and user.get("session_status") == "expired":
                send_session_expired(call.message.chat.id, call.message.message_id)
            else:
                send_login_required(call.message.chat.id, call.message.message_id)
            return
        loyalty_res = api_get_loyalty_profile(user)
        if is_auth_error(loyalty_res):
            send_session_expired(call.message.chat.id, call.message.message_id)
            return
        coins, _ = _extract_loyalty_coins_and_sync(user, loyalty_res)
        markup = build_coin_store_markup()
        text = (
            "💎 <b>𝐏𝐑𝐈𝐌𝐄 𝐑𝐘𝐙𝐄 𝐁𝐎𝐓</b> 💎\n"
            "❖━━━━━━━━━━━━━━━━━━━━❖\n\n"
            "<blockquote>"
            "⚡ <b>Exchange Coins for Free MB</b>\n\n"
            f"💰 <b>Available Coins:</b> <code>{coins:,}</code> Coins"
            "</blockquote>\n\n"
            "✨ <b>Select Package:</b>"
        )
        try:
            bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=markup)
        except Exception:
            bot.send_message(call.message.chat.id, text, reply_markup=markup)

    elif data == "claim_daily_coins":
        if not user or not user.get("access_token"):
            bot.answer_callback_query(call.id, "Please log in first!", show_alert=True)
            send_login_required(call.message.chat.id)
            return

        rec = get_daily_claim_record(user.get("msisdn")) if is_daily_lock_enabled() else None
        if rec:
            bot.answer_callback_query(call.id, "✅ Already claimed today!", show_alert=True)
            reply, markup = _build_already_claimed_reply(user, rec)
            bot.send_message(call.message.chat.id, reply, reply_markup=markup)
            return
            
        check_res = api_get_loyalty_profile(user)
        if is_auth_error(check_res):
            bot.answer_callback_query(call.id, "Session expired, please log in!", show_alert=True)
            send_session_expired(call.message.chat.id)
            return

        coins_before = None
        if check_res.get("status") == "success" and isinstance(check_res.get("data"), dict):
            raw_before = check_res["data"].get("available_point")
            if raw_before is not None:
                coins_before = _safe_int(raw_before, None)

        bot.answer_callback_query(call.id, "Processing coins and spins...")
        anim_mid = play_loading_animation(
            call.message.chat.id,
            "PRIME COIN ENGINE",
            [
                "Connecting to Ryze Loyalty Server...",
                "Scanning Active Spin & Jackpot Rules...",
                "Injecting Custom Target & Claiming Rewards..."
            ]
        )
        status_msg = type("Msg", (), {"message_id": anim_mid})()
        
        logs, total_gained, current_coins, auth_failed = _process_full_coin_claim_detailed(user, coins_before=coins_before)
        if auth_failed:
            invalidate_expired_session(user, notify_user=False, notify_admin=True)
            send_session_expired(call.message.chat.id, status_msg.message_id)
            return
        streak_days, total_claimed = update_user_streak(
            user_id,
            total_gained,
            msisdn=user.get("msisdn"),
            current_coins=current_coins
        )
        
        markup = InlineKeyboardMarkup()
        markup.row(
            InlineKeyboardButton("📊 Balance & Usage", callback_data="my_balance", style="primary"),
            InlineKeyboardButton("⚡ Exchange MB Store", callback_data="coins_buy_menu", style="primary")
        )
        markup.row(
            InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu", style="primary"),
            InlineKeyboardButton("❌ Close", callback_data="close_message", style="danger")
        )
        
        summary_lines = "\n".join(logs) if logs else "• ✅ All rewards were already collected."
        balance_before = coins_before if coins_before is not None else max(0, current_coins - total_gained)
        
        reply = (
            "🎉 <b>Daily Rewards Claimed</b>\n\n"
            f"<blockquote>"
            f"🔥 <b>Current Streak:</b> <b>{streak_days} Days</b>\n"
            f"🏆 <b>Bot Lifetime:</b> <code>{total_claimed:,} Coins</code>\n"
            f"{summary_lines}\n"
            f"🎉 <b>Earned:</b> <code>+{total_gained:,} Coins</code>\n"
            f"💰 <b>Balance Before:</b> <code>{balance_before:,} Coins</code>\n"
            f"💰 <b>Balance After:</b> <code>{current_coins:,} Coins</code>"
            f"</blockquote>"
        )
        bot.edit_message_text(reply, call.message.chat.id, status_msg.message_id, reply_markup=markup)
        
        # NOTIFY ADMIN OF MANUAL CLAIM WITH FRESH USER DATA
        fresh_user = get_user(user_id) or user
        notify_admin_claim(fresh_user, "Manual Button Claim", total_gained, current_coins, streak_days, call.from_user)

    elif data == "claim_milestone_150k":
        if not user or not user.get("access_token"):
            bot.answer_callback_query(call.id, "Please log in first!", show_alert=True)
            send_login_required(call.message.chat.id)
            return

        check_res = api_get_loyalty_profile(user)
        if is_auth_error(check_res):
            bot.answer_callback_query(call.id, "Session expired, please log in!", show_alert=True)
            send_session_expired(call.message.chat.id)
            return

        bot.answer_callback_query(call.id, "Checking 150,000 coins milestone wheel...")
        status_msg = bot.send_message(
            call.message.chat.id,
            "🎯 <b>Checking 7-Day Milestone Jackpot Wheel (150K Coins)...</b>\n<i>Please wait a few moments...</i>"
        )
        handle_milestone_claim(call.message.chat.id, status_msg.message_id, user)

    elif data.startswith("buy_coin_"):
        if not user or not user.get("access_token"):
            bot.answer_callback_query(call.id, "Please log in first!", show_alert=True)
            if user and user.get("session_status") == "expired":
                send_session_expired(call.message.chat.id, call.message.message_id)
            else:
                send_login_required(call.message.chat.id, call.message.message_id)
            return
        pack_id = data.replace("buy_coin_", "")
        if pack_id not in COIN_PACK_MAP:
            bot.answer_callback_query(call.id, "Unknown pack!", show_alert=True)
            return

        p_code, price_raw, name = COIN_PACK_MAP[pack_id]
        loyalty_res = api_get_loyalty_profile(user)
        if is_auth_error(loyalty_res):
            bot.answer_callback_query(call.id, "Session expired, please log in!", show_alert=True)
            send_session_expired(call.message.chat.id, call.message.message_id)
            return

        coins_now, _ = _extract_loyalty_coins_and_sync(user, loyalty_res)
        cost_int = int(price_raw)
        if loyalty_res.get("status") == "success" and coins_now < cost_int:
            bot.answer_callback_query(
                call.id,
                f"⚠️ Insufficient coins! Need {cost_int:,} Coins (Available: {coins_now:,}).",
                show_alert=True
            )
            return

        bot.answer_callback_query(call.id)
        confirm_text = (
            "⚡ <b>Confirm Coin Purchase</b>\n"
            "❖━━━━━━━━━━━━━━━━━━━━❖\n\n"
            "<blockquote>"
            f"📱 <b>SIM:</b> <code>{user.get('msisdn', 'N/A')}</code>\n"
            f"📦 <b>Package:</b> {name}\n"
            f"💰 <b>Your Balance:</b> <code>{coins_now:,} Coins</code>\n"
            f"💸 <b>Cost:</b> <code>{cost_int:,} Coins</code>"
            "</blockquote>\n\n"
            "Are you sure you want to exchange your coins for this package?"
        )
        markup = InlineKeyboardMarkup()
        markup.row(
            InlineKeyboardButton("✅ Confirm Purchase", callback_data=f"confirm_buy_coin_{pack_id}", style="success"),
            InlineKeyboardButton("❌ Cancel", callback_data="coins_buy_menu", style="danger")
        )
        try:
            bot.edit_message_text(confirm_text, call.message.chat.id, call.message.message_id, reply_markup=markup)
        except Exception:
            bot.send_message(call.message.chat.id, confirm_text, reply_markup=markup)

    elif data.startswith("confirm_buy_coin_"):
        if not user or not user.get("access_token"):
            bot.answer_callback_query(call.id, "Please log in first!", show_alert=True)
            if user and user.get("session_status") == "expired":
                send_session_expired(call.message.chat.id, call.message.message_id)
            else:
                send_login_required(call.message.chat.id, call.message.message_id)
            return
        pack_id = data.replace("confirm_buy_coin_", "")
        if pack_id not in COIN_PACK_MAP:
            bot.answer_callback_query(call.id, "Unknown pack!", show_alert=True)
            return

        p_code, price_raw, name = COIN_PACK_MAP[pack_id]
        cost_int = int(price_raw)
        bot.answer_callback_query(call.id, f"Purchasing {name}...")
        try:
            play_loading_animation(
                call.message.chat.id,
                "PRIME COIN STORE",
                [
                    f"Preparing {name}...",
                    "Deducting Loyalty Coins...",
                    "Activating Data Pack on SIM..."
                ],
                message_id=call.message.message_id,
                delay=0.25
            )
        except Exception:
            pass

        res = api_buy_with_coin(user, pack_id, p_code, price_raw)
        if is_auth_error(res):
            send_session_expired(call.message.chat.id, call.message.message_id)
            return
        msg = _extract_api_message(res)

        markup = InlineKeyboardMarkup()
        markup.row(
            InlineKeyboardButton("⚡ Store", callback_data="coins_buy_menu", style="primary"),
            InlineKeyboardButton("🏠 Home", callback_data="main_menu", style="primary"),
            InlineKeyboardButton("❌ Close", callback_data="close_message", style="danger")
        )

        if res.get("status") == "success":
            l_after = api_get_loyalty_profile(user)
            if l_after.get("status") == "success" and isinstance(l_after.get("data"), dict) and l_after["data"].get("available_point") is not None:
                coins_after, _ = _extract_loyalty_coins_and_sync(user, l_after)
            else:
                coins_after = max(0, (user.get("current_coins") or 0) - cost_int)
                sync_sim_and_user_coins(user_id, user.get("msisdn"), coins_after)
            reply = (
                f"🎉 <b>Congratulations! Pack Purchase Successful!</b>\n\n"
                f"📦 <b>Package:</b> {name}\n"
                f"💰 <b>Remaining Coins:</b> <code>{coins_after:,} Coins</code>\n"
                f"📝 <b>Message:</b> {msg}\n\n"
                f"Data has been added to your SIM."
            )
        else:
            reply = (
                f"⚠️ <b>Pack Purchase Failed!</b>\n\n"
                f"📌 <b>Reason:</b> {msg}\n\n"
                f"<i>Note: Please check if your account has sufficient coins.</i>"
            )
        try:
            bot.edit_message_text(reply, call.message.chat.id, call.message.message_id, reply_markup=markup)
        except Exception:
            bot.send_message(call.message.chat.id, reply, reply_markup=markup)

    elif data == "my_balance":
        if not user or not user.get("access_token"):
            bot.answer_callback_query(call.id, "Session logged out or expired. Please log in!", show_alert=True)
            if user and user.get("session_status") == "expired":
                send_session_expired(call.message.chat.id, call.message.message_id)
            else:
                send_login_required(call.message.chat.id, call.message.message_id)
            return
        bot.answer_callback_query(call.id, "Fetching balance & data info...")
        show_coin_balance_view(call.message.chat.id, user, call.message.message_id)

    elif data == "toggle_autoclaim":
        if not user or not user.get("access_token"):
            bot.answer_callback_query(call.id, "Please log in first!", show_alert=True)
            return
        new_val = 0 if user.get("auto_claim", 1) else 1
        save_user(user_id, auto_claim=new_val)
        user = get_user(user_id)
        bot.answer_callback_query(call.id, f"Auto-Claim turned {'ON' if new_val else 'OFF'}")
        try:
            bot.edit_message_text(build_main_menu_text(user), call.message.chat.id, call.message.message_id, reply_markup=build_main_menu(user))
        except Exception:
            pass

    elif data == "autoclaim_toggle_view":
        if not user or not user.get("access_token"):
            bot.answer_callback_query(call.id, "Please log in first!", show_alert=True)
            return
        new_val = 0 if user.get("auto_claim", 1) else 1
        save_user(user_id, auto_claim=new_val)
        user = get_user(user_id)
        bot.answer_callback_query(call.id, f"Auto-Claim turned {'ON' if new_val else 'OFF'}")
        show_autoclaim_view(call.message.chat.id, user, call.message.message_id)

    elif data == "autoclaim_menu":
        if not user or not user.get("access_token"):
            bot.answer_callback_query(call.id, "Please log in first!", show_alert=True)
            return
        bot.answer_callback_query(call.id)
        show_autoclaim_view(call.message.chat.id, user, call.message.message_id)

    elif data == "autoclaim_pick_t1":
        if not user or not user.get("access_token"):
            return
        markup = InlineKeyboardMarkup(row_width=2)
        markup.add(
            InlineKeyboardButton("🕛 12:00 PM (12:00)", callback_data="set_slot_1_12:00", style="primary"),
            InlineKeyboardButton("🌙 12:00 AM (00:00)", callback_data="set_slot_1_00:00", style="primary")
        )
        markup.add(
            InlineKeyboardButton("🌅 06:00 AM (06:00)", callback_data="set_slot_1_06:00", style="primary"),
            InlineKeyboardButton("☀️ 09:00 AM (09:00)", callback_data="set_slot_1_09:00", style="primary")
        )
        markup.add(
            InlineKeyboardButton("🕒 03:00 PM (15:00)", callback_data="set_slot_1_15:00", style="primary"),
            InlineKeyboardButton("🌆 06:00 PM (18:00)", callback_data="set_slot_1_18:00", style="primary")
        )
        markup.add(
            InlineKeyboardButton("🌃 09:00 PM (21:00)", callback_data="set_slot_1_21:00", style="primary"),
            InlineKeyboardButton("🌙 11:00 PM (23:00)", callback_data="set_slot_1_23:00", style="primary")
        )
        markup.add(
            InlineKeyboardButton("✍️ Custom Time", callback_data="prompt_custom_time_1", style="primary")
        )
        markup.add(
            InlineKeyboardButton("🔙 Back", callback_data="autoclaim_menu", style="danger")
        )
        text = (
            "🕒 <b>Select First Auto-Claim Time</b>\n\n"
            "Choose a preset time below or tap <b>Custom Time</b>:"
        )
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=markup)

    elif data == "autoclaim_pick_t2":
        if not user or not user.get("access_token"):
            return
        markup = InlineKeyboardMarkup(row_width=2)
        markup.add(
            InlineKeyboardButton("🌙 12:00 AM (00:00)", callback_data="set_slot_2_00:00", style="primary"),
            InlineKeyboardButton("🕛 12:00 PM (12:00)", callback_data="set_slot_2_12:00", style="primary")
        )
        markup.add(
            InlineKeyboardButton("🌅 06:00 AM (06:00)", callback_data="set_slot_2_06:00", style="primary"),
            InlineKeyboardButton("☀️ 09:00 AM (09:00)", callback_data="set_slot_2_09:00", style="primary")
        )
        markup.add(
            InlineKeyboardButton("🕒 03:00 PM (15:00)", callback_data="set_slot_2_15:00", style="primary"),
            InlineKeyboardButton("🌆 06:00 PM (18:00)", callback_data="set_slot_2_18:00", style="primary")
        )
        markup.add(
            InlineKeyboardButton("🌃 09:00 PM (21:00)", callback_data="set_slot_2_21:00", style="primary"),
            InlineKeyboardButton("🌙 11:00 PM (23:00)", callback_data="set_slot_2_23:00", style="primary")
        )
        markup.add(
            InlineKeyboardButton("✍️ Custom Time", callback_data="prompt_custom_time_2", style="primary")
        )
        markup.add(
            InlineKeyboardButton("🔙 Back", callback_data="autoclaim_menu", style="danger")
        )
        text = (
            "🕒 <b>Select Second Auto-Claim Time</b>\n\n"
            "Choose a preset time below or tap <b>Custom Time</b>:"
        )
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=markup)

    elif data.startswith("set_slot_1_"):
        time_val = data.replace("set_slot_1_", "")
        claim_times = user.get("claim_times") or "00:00,12:00"
        slots = [s.strip() for s in claim_times.split(",") if s.strip()]
        t1 = time_val
        t2 = slots[1] if len(slots) > 1 else "12:00"
        new_claim_times = f"{t1},{t2}"
        save_user(user_id, claim_times=new_claim_times, auto_claim=1)
        user = get_user(user_id)
        bot.answer_callback_query(call.id, f"✅ Time 1 set to {t1}!", show_alert=True)
        show_autoclaim_view(call.message.chat.id, user, call.message.message_id)

    elif data.startswith("set_slot_2_"):
        time_val = data.replace("set_slot_2_", "")
        claim_times = user.get("claim_times") or "00:00,12:00"
        slots = [s.strip() for s in claim_times.split(",") if s.strip()]
        t1 = slots[0] if len(slots) > 0 else "00:00"
        t2 = time_val
        new_claim_times = f"{t1},{t2}"
        save_user(user_id, claim_times=new_claim_times, auto_claim=1)
        user = get_user(user_id)
        bot.answer_callback_query(call.id, f"✅ Time 2 set to {t2}!", show_alert=True)
        show_autoclaim_view(call.message.chat.id, user, call.message.message_id)

    elif data == "prompt_custom_time_1":
        save_user(user_id, state="WAITING_TIME1")
        markup = InlineKeyboardMarkup()
        markup.add(InlineKeyboardButton("❌ Cancel", callback_data="autoclaim_menu", style="danger"))
        bot.edit_message_text(
            "✍️ <b>Enter First Auto-Claim Time:</b>\n\n"
            "Send the time in 24-hour format (HH:MM).\n"
            "<i>(e.g., <code>12:00</code> for 12 PM, <code>00:00</code> for midnight, <code>08:30</code> for 8:30 AM)</i>",
            call.message.chat.id,
            call.message.message_id,
            reply_markup=markup
        )

    elif data == "prompt_custom_time_2":
        save_user(user_id, state="WAITING_TIME2")
        markup = InlineKeyboardMarkup()
        markup.add(InlineKeyboardButton("❌ Cancel", callback_data="autoclaim_menu", style="danger"))
        bot.edit_message_text(
            "✍️ <b>Enter Second Auto-Claim Time:</b>\n\n"
            "Send the time in 24-hour format (HH:MM).\n"
            "<i>(e.g., <code>12:00</code> for 12 PM, <code>00:00</code> for midnight, <code>22:15</code> for 10:15 PM)</i>",
            call.message.chat.id,
            call.message.message_id,
            reply_markup=markup
        )

    elif data == "autoclaim_reset_default":
        save_user(user_id, claim_times="00:00,12:00", auto_claim=1)
        user = get_user(user_id)
        bot.answer_callback_query(call.id, "🔄 Default times (12:00 PM & 12:00 AM BST) restored!", show_alert=True)
        show_autoclaim_view(call.message.chat.id, user, call.message.message_id)

    elif data in ["autoclaim_enable", "autoclaim_disable"]:
        new_val = 1 if data == "autoclaim_enable" else 0
        save_user(user_id, auto_claim=new_val)
        user = get_user(user_id)
        status_txt = "enabled" if new_val == 1 else "disabled"
        bot.answer_callback_query(call.id, f"Auto-Claim has been {status_txt}!")
        show_autoclaim_view(call.message.chat.id, user, call.message.message_id)

    elif data == "autoclaim_run_now":
        if not user or not user.get("access_token"):
            bot.answer_callback_query(call.id, "Please log in first!", show_alert=True)
            return
        rec = get_daily_claim_record(user.get("msisdn")) if is_daily_lock_enabled() else None
        if rec:
            bot.answer_callback_query(call.id, "✅ Already claimed today!", show_alert=True)
            reply, markup = _build_already_claimed_reply(user, rec)
            bot.send_message(call.message.chat.id, reply, reply_markup=markup)
            return
        bot.answer_callback_query(call.id, "Starting auto-claim...")
        bot.send_message(call.message.chat.id, "⏳ <b>Running manual auto-claim test...</b>\n<i>Checking coins and spins...</i>")
        run_auto_claim_for_user(user, trigger_name="Manual Test")

    elif data in ["logout_prompt", "logout_confirm"]:
        if not user or not user.get("access_token"):
            bot.answer_callback_query(call.id, "You are not logged in!", show_alert=True)
            return
        bot.answer_callback_query(call.id)
        phone = user.get("msisdn", "N/A")
        text = (
            "💎 <b>𝐏𝐑𝐈𝐌𝐄 𝐑𝐘𝐙𝐄 𝐁𝐎𝐓</b> 💎\n"
            "❖━━━━━━━━━━━━━━━━━━━━❖\n\n"
            "<blockquote>"
            "⚠️ <b>Confirm Logout</b>\n\n"
            f"Are you sure you want to log out from your Ryze account (<code>{phone}</code>)?\n"
            "Auto-claim will be paused until you log in again."
            "</blockquote>\n\n"
            "✨ <b>Please select an option:</b>"
        )
        markup = InlineKeyboardMarkup()
        markup.row(InlineKeyboardButton("✅ Yes, Logout", callback_data="logout_confirmed", style="danger"))
        markup.row(InlineKeyboardButton("❌ Cancel", callback_data="main_menu", style="primary"))
        try:
            bot.edit_message_text(
                text,
                call.message.chat.id,
                call.message.message_id,
                reply_markup=markup
            )
        except Exception:
            bot.send_message(call.message.chat.id, text, reply_markup=markup)

    elif data == "logout_confirmed":
        old_user = get_user(user_id)
        old_phone = old_user.get("msisdn") if old_user else "N/A"
        handle_user_logout(user_id)
        bot.answer_callback_query(call.id, "Logout successful!")
        notify_admin_logout(old_user or {"user_id": user_id}, call.from_user, action="Logged out from Active SIM", msisdn=old_phone)
        text = (
            "💎 <b>𝐏𝐑𝐈𝐌𝐄 𝐑𝐘𝐙𝐄 𝐁𝐎𝐓</b> 💎\n"
            "❖━━━━━━━━━━━━━━━━━━━━❖\n\n"
            "<blockquote>"
            "🚪 <b>Logged Out Successfully</b>\n\n"
            "Your Ryze account has been logged out.\n"
            "All previous coin rewards and streaks are securely saved."
            "</blockquote>\n\n"
            "👉 To login again, tap <b>Login Account</b> below or type /login."
        )
        markup = InlineKeyboardMarkup()
        markup.row(InlineKeyboardButton("⚡ Login Account", callback_data="start_login", style="success"))
        markup.row(InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu", style="primary"))
        try:
            bot.edit_message_text(
                text,
                call.message.chat.id,
                call.message.message_id,
                reply_markup=markup
            )
        except Exception:
            bot.send_message(call.message.chat.id, text, reply_markup=markup)

    # ================= ADMIN CALLBACK HANDLERS =================
    elif data == "admin_refresh_report":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Unauthorized", show_alert=True)
            return
        bot.answer_callback_query(call.id, "Refreshing Admin Hub...")
        render_admin_dashboard(call.message.chat.id, call.message.message_id)

    elif data == "admin_toggle_pause":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Unauthorized", show_alert=True)
            return
        cur = get_setting("bot_access_mode", "public")
        new_mode = "paused" if cur == "public" else "public"
        set_setting("bot_access_mode", new_mode)
        disp = "PAUSED (Only Whitelist & Admin)" if new_mode == "paused" else "PUBLIC (Everyone can use)"
        bot.answer_callback_query(call.id, f"Bot is now: {disp}", show_alert=True)
        render_admin_dashboard(call.message.chat.id, call.message.message_id)

    elif data == "admin_toggle_alerts":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Unauthorized", show_alert=True)
            return
        cur = get_setting("admin_alerts_enabled", "1")
        new_val = "0" if cur == "1" else "1"
        set_setting("admin_alerts_enabled", new_val)
        disp = "LIVE ALERTS ON" if new_val == "1" else "MUTED"
        bot.answer_callback_query(call.id, f"Admin Alerts: {disp}", show_alert=True)
        render_admin_dashboard(call.message.chat.id, call.message.message_id)

    elif data == "admin_claim_time_menu":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Unauthorized", show_alert=True)
            return
        render_claim_time_menu(call.message.chat.id, call.message.message_id)

    elif data.startswith("admin_set_time_"):
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Unauthorized", show_alert=True)
            return
        t_val = data.replace("admin_set_time_", "")
        if t_val == "custom":
            save_user(user_id, state="AWAIT_CUSTOM_CLAIM_TIME")
            bot.edit_message_text(
                "🕒 <b>Set Custom Auto-Claim Time</b>\n\n"
                "Please type your desired daily auto-claim time in 24-hour format <code>HH:MM</code>:\n"
                "<i>(Example: <code>12:05</code> or <code>00:05</code>)</i>",
                call.message.chat.id,
                call.message.message_id
            )
        else:
            set_setting("auto_claim_time", t_val)
            bot.answer_callback_query(call.id, f"Auto-claim scheduled for {t_val} BST daily!", show_alert=True)
            render_admin_dashboard(call.message.chat.id, call.message.message_id)

    elif data == "admin_whitelist_menu":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Unauthorized", show_alert=True)
            return
        render_whitelist_menu(call.message.chat.id, call.message.message_id)

    elif data == "admin_wl_add":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Unauthorized", show_alert=True)
            return
        save_user(user_id, state="AWAIT_WHITELIST_ADD")
        bot.edit_message_text(
            "➕ <b>Add VIP User to Whitelist</b>\n\n"
            "Please send the user's <b>Telegram User ID</b> (e.g. <code>123456789</code>)\n"
            "or <b>@username</b> (e.g. <code>@john_doe</code>):\n\n"
            "<i>(Type /cancel to abort)</i>",
            call.message.chat.id,
            call.message.message_id
        )

    elif data == "admin_wl_remove":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Unauthorized", show_alert=True)
            return
        save_user(user_id, state="AWAIT_WHITELIST_REMOVE")
        bot.edit_message_text(
            "➖ <b>Remove VIP User from Whitelist</b>\n\n"
            "Please send the user's <b>Telegram User ID</b> or <b>@username</b> to remove:\n\n"
            "<i>(Type /cancel to abort)</i>",
            call.message.chat.id,
            call.message.message_id
        )

    elif data == "admin_prompt_broadcast":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Unauthorized", show_alert=True)
            return
        save_user(user_id, state="AWAIT_BROADCAST_INPUT")
        bot.edit_message_text(
            "📢 <b>Broadcast Announcement</b>\n\n"
            "Please send the announcement message you want to broadcast to all registered subscribers.\n\n"
            "<i>(Supports HTML formatting like &lt;b&gt;, &lt;i&gt;, &lt;code&gt;. Send /cancel to abort.)</i>",
            call.message.chat.id,
            call.message.message_id
        )

    elif data == "admin_prompt_pause_msg":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Unauthorized", show_alert=True)
            return
        save_user(user_id, state="AWAIT_PAUSE_MSG_INPUT")
        cur_msg = get_setting("pause_custom_message", "Default Notice")
        bot.edit_message_text(
            "📝 <b>Edit Custom Pause Notice</b>\n\n"
            f"<b>Current Notice:</b>\n<blockquote>{cur_msg}</blockquote>\n\n"
            "Please send the new custom pause message text:\n"
            "<i>(Supports HTML formatting. Send /cancel to abort.)</i>",
            call.message.chat.id,
            call.message.message_id
        )

    elif data == "admin_claim_all_users":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Unauthorized", show_alert=True)
            return
        bot.answer_callback_query(call.id, "⚡ Starting fleet claim in background...")
        bot.edit_message_text(
            "⚡ <b>Executing Fleet Auto-Claim...</b>\n\n"
            "<i>Connecting to Ryze servers in background thread. Full GP-style report will arrive upon completion...</i>",
            call.message.chat.id,
            call.message.message_id
        )
        threading.Thread(target=execute_claim_all_users, args=(call.message.message_id,), daemon=True).start()

    elif data.startswith("admin_telemetry_page_"):
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Unauthorized", show_alert=True)
            return
        p_num = int(data.replace("admin_telemetry_page_", ""))
        show_telemetry_view(call.message.chat.id, call.message.message_id, page=p_num)

    elif data == "admin_export_db":
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "Unauthorized", show_alert=True)
            return
        bot.answer_callback_query(call.id, "Exporting database files...")
        checkpoint_db()
        if os.path.exists(BACKUP_FILE):
            with open(BACKUP_FILE, "rb") as f:
                bot.send_document(call.message.chat.id, f, caption="users_backup.json")
        if os.path.exists(DB_FILE):
            with open(DB_FILE, "rb") as f:
                bot.send_document(call.message.chat.id, f, caption="ryze_users.db")

# ================= MESSAGE INPUT HANDLER (STATE MACHINE) =================
@bot.message_handler(func=lambda msg: True, content_types=["text"])
def handle_text_inputs(message):
    text = (message.text or "").strip()
    if text.startswith("/"):
        return

    user_id = message.from_user.id
    user = get_user(user_id)
    
    clean_digits = "".join(filter(str.isdigit, text))
    clean_number = None
    if clean_digits.startswith("8801") and len(clean_digits) == 13:
        clean_number = "0" + clean_digits[3:]
    elif clean_digits.startswith("01") and len(clean_digits) == 11:
        clean_number = clean_digits
    elif clean_digits.startswith("1") and len(clean_digits) == 10:
        clean_number = "0" + clean_digits

    state = user["state"] if user and user.get("state") else None
    
    # 0. Admin State Interceptions
    if is_admin(user_id) and state:
        if text.lower() in ["/cancel", "cancel", "exit"]:
            save_user(user_id, state=None)
            bot.send_message(message.chat.id, "❌ <i>Action aborted. Returning to Admin Hub...</i>")
            render_admin_dashboard(message.chat.id, None)
            return

        if state == "AWAIT_CH_ADD":
            save_user(user_id, state=None)
            if "|" in text:
                c_ref, c_title = [p.strip() for p in text.split("|", 1)]
            else:
                c_ref, c_title = text.strip(), None
            ref_saved, title_saved = add_required_channel(c_ref, c_title)
            bot.send_message(message.chat.id, f"✅ <b>Channel Added:</b> <b>{title_saved}</b> (<code>{ref_saved}</code>)")
            render_channel_manager_menu(message.chat.id, None)
            return

        if state == "AWAIT_CH_REMOVE":
            save_user(user_id, state=None)
            removed = remove_required_channel(text)
            bot.send_message(message.chat.id, f"🗑️ <b>Channel Removed:</b> <code>{removed}</code>")
            render_channel_manager_menu(message.chat.id, None)
            return

        if state == "AWAIT_BRAND_NAME":
            save_user(user_id, state=None)
            if text.strip():
                set_setting("bot_brand_name", text.strip())
                bot.send_message(message.chat.id, f"✅ <b>Bot Title Updated:</b> <code>{text.strip()}</code>")
            render_branding_menu(message.chat.id, None)
            return

        if state == "AWAIT_TAGLINE":
            save_user(user_id, state=None)
            if text.strip():
                set_setting("welcome_tagline", text.strip())
                bot.send_message(message.chat.id, f"✅ <b>Tagline Updated:</b> <i>{text.strip()}</i>")
            render_branding_menu(message.chat.id, None)
            return

        if state == "AWAIT_SUPPORT_URL":
            save_user(user_id, state=None)
            url_val = text.strip()
            if url_val.startswith("https://") or url_val.startswith("http://"):
                set_setting("support_url", url_val)
                bot.send_message(message.chat.id, f"✅ <b>Channel/Support URL Updated:</b> <code>{url_val}</code>")
            else:
                bot.send_message(message.chat.id, "⚠️ Invalid URL. Must start with <code>https://</code>")
            render_branding_menu(message.chat.id, None)
            return

        if state == "AWAIT_ADMIN_MAX_CLAIM_LIMIT":
            save_user(user_id, state=None)
            parsed = parse_coin_amount(text)
            if parsed is None or parsed < MIN_CUSTOM_CLAIM or parsed > MAX_CUSTOM_CLAIM:
                bot.send_message(
                    message.chat.id,
                    f"⚠️ Invalid amount. Enter a value between <code>1.5M</code> ({MIN_CUSTOM_CLAIM:,}) and <code>5B</code> ({MAX_CUSTOM_CLAIM:,})."
                )
            else:
                set_setting("max_custom_claim_limit", str(parsed))
                bot.send_message(
                    message.chat.id,
                    f"✅ <b>Max Custom Claim Limit updated!</b>\n⭐ Limit: <code>{parsed:,} Coins/day</code> ({format_coin_short(parsed)})"
                )
            render_admin_dashboard(message.chat.id, None)
            return

        if state == "AWAIT_CUSTOM_SIM_LIMIT":
            save_user(user_id, state=None)
            val = text.strip().lower()
            if val in ["0", "unlimited", "none", "inf"]:
                set_setting("max_sim_limit", "0")
                bot.send_message(message.chat.id, "✅ <b>User SIM capacity set to: UNLIMITED</b>")
            elif val.isdigit():
                val_int = min(int(val), 100)
                set_setting("max_sim_limit", str(val_int))
                bot.send_message(message.chat.id, f"✅ <b>User SIM capacity set to: {val_int} SIMs max</b>")
            else:
                bot.send_message(message.chat.id, "⚠️ Invalid input. Enter a number or 'unlimited'.")
            render_admin_dashboard(message.chat.id, None)
            return

        elif state == "AWAIT_PAUSE_MSG_INPUT":
            save_user(user_id, state=None)
            new_msg = text.strip()
            if new_msg:
                set_setting("pause_custom_message", new_msg)
                bot.send_message(message.chat.id, f"✅ <b>Custom Pause Notice Updated!</b>\n\n<b>New Notice:</b>\n<blockquote>{new_msg}</blockquote>")
            else:
                bot.send_message(message.chat.id, "❌ Notice cannot be empty.")
            render_admin_dashboard(message.chat.id, None)
            return

        elif state == "AWAIT_BROADCAST_INPUT":
            save_user(user_id, state=None)
            b_msg = text.strip()
            if not b_msg:
                bot.send_message(message.chat.id, "❌ Broadcast message cannot be empty.")
                render_admin_dashboard(message.chat.id, None)
                return
            bot.send_message(message.chat.id, "📢 <b>Broadcasting message to all subscribers...</b>")
            def do_broadcast():
                all_u = get_all_users()
                sent = 0
                failed = 0
                for target_u in all_u:
                    tid = target_u.get("user_id")
                    if not tid:
                        continue
                    try:
                        bot.send_message(tid, f"📢 <b>Announcement from Admin:</b>\n\n{b_msg}")
                        sent += 1
                        time.sleep(0.05)
                    except Exception:
                        failed += 1
                report = (
                    f"📢 <b>Broadcast Complete!</b>\n\n"
                    f"• Delivered: <b>{sent} Subscribers</b>\n"
                    f"• Failed/Blocked: <b>{failed} Subscribers</b>\n"
                    f"• Total Audience: <b>{len(all_u)} Subscribers</b>"
                )
                bot.send_message(message.chat.id, report)
            threading.Thread(target=do_broadcast, daemon=True).start()
            return

        elif state == "AWAIT_CUSTOM_CLAIM_TIME":
            val = text.strip()
            match = re.match(r"^([01]?\d|2[0-3]):([0-5]\d)$", val)
            if match:
                hh, mm = match.groups()
                formatted_time = f"{int(hh):02d}:{int(mm):02d}"
                set_setting("auto_claim_time", formatted_time)
                save_user(user_id, state=None)
                bot.send_message(message.chat.id, f"✅ <b>Daily Auto-Claim Time set to:</b> <code>{formatted_time} BST</code>")
            else:
                bot.send_message(message.chat.id, "⚠️ That time wasn't recognized. Please enter <code>HH:MM</code> in 24-hour format (for example <code>7:05</code> or <code>19:05</code>). Your custom-time prompt is still active.")
                return
            render_admin_dashboard(message.chat.id, None)
            return

        elif state == "AWAIT_WHITELIST_ADD":
            save_user(user_id, state=None)
            target = text.strip()
            add_to_whitelist(target, added_by=user_id)
            bot.send_message(message.chat.id, f"✅ <b>Added to Whitelist:</b> <code>{target}</code>")
            render_whitelist_menu(message.chat.id, None)
            return

        elif state == "AWAIT_WHITELIST_REMOVE":
            save_user(user_id, state=None)
            target = text.strip()
            remove_from_whitelist(target)
            bot.send_message(message.chat.id, f"🗑️ <b>Removed from Whitelist:</b> <code>{target}</code>")
            render_whitelist_menu(message.chat.id, None)
            return

    # Check access permission for regular users
    if not is_admin(user_id):
        if not check_user_access(message):
            return

    # Handling Custom Daily Claim Amount Input (up to 5B)
    if state == "WAITING_CUSTOM_CLAIM_AMOUNT":
        max_lim = get_max_custom_claim_limit(user_id)
        parsed = parse_coin_amount(text)
        if parsed is None or parsed < MIN_CUSTOM_CLAIM or parsed > max_lim:
            markup = InlineKeyboardMarkup()
            markup.row(InlineKeyboardButton("❌ Cancel", callback_data="custom_claim_menu", style="danger"))
            bot.send_message(
                message.chat.id,
                f"⚠️ <b>Invalid Amount!</b>\n"
                f"Enter an amount between <code>{MIN_CUSTOM_CLAIM:,}</code> (1.5M) and <code>{max_lim:,}</code> ({format_coin_short(max_lim)}).\n"
                f"<i>Examples: <code>50M</code>, <code>500M</code>, <code>1B</code>, <code>5B</code></i>",
                reply_markup=markup
            )
            return
        save_user(user_id, custom_claim_amount=parsed, state=None)
        user = get_user(user_id)
        bot.send_message(
            message.chat.id,
            f"✅ <b>Custom amount saved!</b>\n\n"
            f"⭐ <b>Daily claim:</b> <code>{parsed:,} Coins/day</code> (<b>{format_coin_short(parsed)}</b>)"
        )
        show_custom_claim_menu(message.chat.id, user)
        return

    # 0. Handling Custom Auto-Claim Time Input
    if state in ["WAITING_TIME1", "WAITING_TIME2"]:
        import re
        m = re.match(r"^([01]?\d|2[0-3]):([0-5]\d)$", text)
        if not m:
            bot.send_message(
                message.chat.id,
                "⚠️ <b>Invalid Time Format!</b>\nPlease enter time in <code>HH:MM</code> 24-hour format (e.g., <code>12:00</code>, <code>00:00</code>, or <code>18:30</code>):"
            )
            return
        h = int(m.group(1))
        m_min = int(m.group(2))
        formatted_time = f"{h:02d}:{m_min:02d}"
        
        claim_times = (user.get("claim_times") if user else None) or "00:00,12:00"
        slots = [s.strip() for s in claim_times.split(",") if s.strip()]
        t1 = slots[0] if len(slots) > 0 else "00:00"
        t2 = slots[1] if len(slots) > 1 else "12:00"
        
        if state == "WAITING_TIME1":
            t1 = formatted_time
            slot_label = "1st"
        else:
            t2 = formatted_time
            slot_label = "2nd"
            
        new_claim_times = f"{t1},{t2}"
        save_user(user_id, claim_times=new_claim_times, auto_claim=1, state=None)
        user = get_user(user_id)
        bot.send_message(
            message.chat.id,
            f"✅ <b>Your {slot_label} auto-claim time was updated successfully!</b>\n\n"
            f"🕒 <b>New Time:</b> <code>{formatted_time}</code> (BST)\n📅 <b>Active Routine:</b> {t1} & {t2}"
        )
        show_autoclaim_view(message.chat.id, user)
        return

    # If state is WAITING_MSISDN or user typed a valid phone number directly in chat
    if state == "WAITING_MSISDN" or (clean_number and state != "WAITING_OTP"):
        if not clean_number:
            markup = InlineKeyboardMarkup()
            markup.row(
                InlineKeyboardButton("🏠 Home", callback_data="main_menu", style="primary"),
                InlineKeyboardButton("❌ Cancel", callback_data="main_menu", style="danger")
            )
            bot.send_message(
                message.chat.id,
                "⚠️ <b>Invalid Phone Number!</b>\nPlease enter a valid 11-digit Ryze number (e.g., <code>01912345678</code>):",
                reply_markup=markup
            )
            return

        sims = get_user_sims(user_id)
        max_sims = get_max_sim_limit()
        if not is_admin(user_id) and max_sims > 0 and len(sims) >= max_sims and clean_number not in [s["msisdn"] for s in sims]:
            bot.send_message(
                message.chat.id,
                f"⚠️ <b>SIM Limit Reached:</b> Regular users can add up to <b>{max_sims} SIM cards</b> max.\n"
                f"Contact the bot administrator to increase your capacity."
            )
            return
            
        if not user:
            save_user(
                user_id,
                first_name=message.from_user.first_name,
                username=message.from_user.username
            )
            user = get_user(user_id)

        anim_mid = play_loading_animation(
            message.chat.id,
            "PRIME OTP GATEWAY",
            [
                f"Validating SIM {clean_number}...",
                "Establishing Encrypted Handshake...",
                "Dispatching OTP Code..."
            ],
            delay=0.25
        )
        status_msg = type("Msg", (), {"message_id": anim_mid})()
        res = api_send_otp(user, clean_number)
        
        if res.get("status") == "success" and "data" in res:
            otp_token = res["data"].get("otp_token")
            save_user(user_id, msisdn=clean_number, otp_token=otp_token, state="WAITING_OTP")
            
            markup = InlineKeyboardMarkup()
            markup.row(
                InlineKeyboardButton("🔄 Resend OTP", callback_data="resend_otp_now", style="primary"),
                InlineKeyboardButton("📱 Change Number", callback_data="start_login", style="primary")
            )
            markup.row(
                InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu", style="primary"),
                InlineKeyboardButton("❌ Cancel", callback_data="main_menu", style="danger")
            )
            bot.edit_message_text(
                f"✅ <b>OTP Code Sent!</b>\n\n"
                f"📱 <b>Number:</b> <code>{clean_number}</code>\n"
                f"Please enter the <b>4 or 6-digit OTP code</b> received on your phone:",
                message.chat.id,
                status_msg.message_id,
                reply_markup=markup
            )
        else:
            err_msg = res.get("message", "Failed to send OTP.")
            if "error" in res and isinstance(res["error"], dict) and "description" in res["error"]:
                err_msg += f"\n<i>{res['error']['description']}</i>"
            markup = InlineKeyboardMarkup()
            markup.row(
                InlineKeyboardButton("🏠 Home", callback_data="main_menu", style="primary"),
                InlineKeyboardButton("❌ Close", callback_data="close_message", style="danger")
            )
            bot.edit_message_text(
                f"❌ <b>Request Failed:</b> {err_msg}\n\n"
                "ℹ️ <i>Tip: If you requested an OTP recently, Ryze may limit requests for 2-3 minutes. Please wait 2 minutes and try again.</i>",
                message.chat.id,
                status_msg.message_id,
                reply_markup=markup
            )
        return

    # 2. Waiting for OTP Code
    elif state == "WAITING_OTP" or (user and user.get("otp_token") and text.isdigit() and len(text) in [4, 6]):
        otp = text.strip()
        if not (otp.isdigit() and len(otp) in [4, 6]):
            bot.send_message(message.chat.id, "⚠️ Please enter a valid 4 or 6-digit numeric OTP code:")
            return
            
        anim_mid = play_loading_animation(
            message.chat.id,
            "PRIME AUTHENTICATION",
            [
                "Verifying OTP Token...",
                "Syncing Ryze Profile & Coins...",
                "Activating 24/7 Auto-Claim Session..."
            ],
            delay=0.25
        )
        status_msg = type("Msg", (), {"message_id": anim_mid})()
        res = api_login_otp(user, otp)
        
        if res.get("status") == "success" and "data" in res:
            token_data = res["data"]
            access_token = token_data.get("access_token")
            refresh_token = token_data.get("refresh_token")
            expires_at = token_data.get("expires_at")
            now_bst_str = datetime.now(BST).strftime("%Y-%m-%d %I:%M:%S %p")
            
            save_user(
                user_id,
                access_token=access_token,
                refresh_token=refresh_token,
                expires_at=expires_at,
                state=None,
                auto_claim=1,
                claim_times=user.get("claim_times") or "00:00,12:00",
                first_name=message.from_user.first_name,
                username=message.from_user.username,
                login_date=now_bst_str,
                session_status="active"
            )
            add_or_update_sim(
                user_id,
                user.get("msisdn"),
                access_token,
                refresh_token,
                expires_at=expires_at,
                device_id=user.get("device_id"),
                otp_token=user.get("otp_token")
            )
            clear_expired_session_alert(user_id, user.get("msisdn"))
            user = get_user(user_id)
            
            # Fetch loyalty coins & live balance
            l_res = api_get_loyalty_profile(user)
            coins_now, _ = _extract_loyalty_coins_and_sync(user, l_res)
            
            me_res = api_get_me(user)
            data_str = "0 MB"
            voice_bal = 0
            if me_res.get("status") == "success" and "data" in me_res:
                rem_bal = me_res["data"].get("balance_info", {}).get("remaining_balance", {})
                d_mb = rem_bal.get("data_balance", 0.0)
                data_str = f"{d_mb/1024:.2f} GB" if d_mb >= 1024 else f"{d_mb:.0f} MB"
                voice_bal = rem_bal.get("voice_balance", 0)
                
            bot.edit_message_text(
                "✅ <b>Logged In Successfully</b>\n\n"
                f"<blockquote>"
                f"📱 <b>SIM:</b> <code>{user['msisdn']}</code>\n"
                f"🪙 <b>Ryze Coins:</b> <code>{coins_now:,} Coins</code>\n"
                f"🌐 <b>Data:</b> <code>{data_str}</code> | 📞 <b>Minutes:</b> <code>{voice_bal} Mins</code>\n"
                f"⏰ <b>Auto-Claim:</b> Active <i>(12:00 PM & 12:00 AM BST)</i>"
                f"</blockquote>\n\n"
                "✨ <b>Select:</b>",
                message.chat.id,
                status_msg.message_id,
                reply_markup=build_main_menu(user)
            )
            
            # SEND REAL-TIME REPORT TO ADMIN
            notify_admin_login(user, message.from_user, coins_now, data_str, voice_bal)
        else:
            err_msg = res.get("message", "Invalid OTP code entered.")
            if "error" in res and isinstance(res["error"], dict) and "description" in res["error"]:
                err_msg += f"\n<i>{res['error']['description']}</i>"
            markup = InlineKeyboardMarkup()
            markup.row(
                InlineKeyboardButton("🏠 Home", callback_data="main_menu", style="primary"),
                InlineKeyboardButton("❌ Cancel", callback_data="main_menu", style="danger")
            )
            bot.edit_message_text(f"❌ <b>Login Failed:</b> {err_msg}\n\nPlease enter the correct code again:", message.chat.id, status_msg.message_id, reply_markup=markup)
    else:
        if not user or not user.get("access_token"):
            send_login_required(message.chat.id)
        else:
            cmd_start(message)

# ================= RUN SERVER & BOT =================
if __name__ == "__main__":
    import signal
    print(f"[*] Starting Ryze Telegram Bot & Flask server on port {PORT} (data: {DATA_DIR})...")
    
    # 1. Start Flask web server in background thread
    t_flask = threading.Thread(target=run_flask, daemon=True)
    t_flask.start()
    
    # 2. Start Render Keep-alive worker thread only when running on Render
    if RENDER_EXTERNAL_URL or os.environ.get("RENDER_EXTERNAL_HOSTNAME"):
        t_keep = threading.Thread(target=keep_alive_worker, daemon=True)
        t_keep.start()
    
    # 3. Start Daily Auto-Claim scheduler daemon thread (Default: 12:05 BST, runs even when paused)
    t_auto = threading.Thread(target=background_autoclaim_daemon, daemon=True)
    t_auto.start()

    # 3b. Start 2-Hour Proactive Session Keep-Alive & Rolling Refresh Daemon
    t_session = threading.Thread(target=ryze_session_keepalive_daemon, daemon=True)
    t_session.start()

    # 3c. Periodic persistence backup (local snapshot + Gist safety net)
    start_periodic_cloud_backup()
    trigger_cloud_backup_async()
    
    # 4. Set bot slash commands in Telegram menu
    try:
        bot.set_my_commands([
            telebot.types.BotCommand("start", "Main Menu & Dashboard"),
            telebot.types.BotCommand("balance", "Check Balance, Data & Minutes"),
            telebot.types.BotCommand("data", "Internet Data Balance"),
            telebot.types.BotCommand("minute", "Voice Minutes Balance"),
            telebot.types.BotCommand("claim", "Claim Daily Coins Now"),
            telebot.types.BotCommand("coins", "Coins Balance & Free MB Store"),
            telebot.types.BotCommand("autoclaim", "Auto-Claim Schedule & Settings"),
            telebot.types.BotCommand("claim150k", "150,000 Coins Milestone Wheel"),
            telebot.types.BotCommand("buy", "Exchange Coins for Free MB"),
            telebot.types.BotCommand("login", "Login with Ryze Number"),
            telebot.types.BotCommand("logout", "Logout Account"),
            telebot.types.BotCommand("help", "Commands Guide & Usage Rules"),
            telebot.types.BotCommand("admin", "Admin Hub & Telemetry Dashboard")
        ])
    except Exception as e:
        print("[!] set_my_commands error:", e)
    
    shutdown_event = threading.Event()

    def _handle_shutdown(signum, frame):
        if not shutdown_event.is_set():
            print(f"[*] Received signal {signum}, stopping bot gracefully...")
            shutdown_event.set()
            try:
                bot.stop_polling()
            except Exception:
                pass
            try:
                print("[CloudDB] Final backup before shutdown...")
                _do_cloud_push_once()
            except Exception as e:
                print(f"[CloudDB] ❌ Final backup failed: {e}.")
            checkpoint_db()

    signal.signal(signal.SIGTERM, _handle_shutdown)
    signal.signal(signal.SIGINT, _handle_shutdown)

    # 5. Start Telebot Long Polling
    print("[*] Telegram Bot polling started successfully!")
    while not shutdown_event.is_set():
        try:
            bot.infinity_polling(timeout=25, long_polling_timeout=25)
        except KeyboardInterrupt:
            break
        except Exception as e:
            if shutdown_event.is_set():
                break
            print(f"[!] Polling error: {e}. Restarting in 5s...")
            time.sleep(5)
    checkpoint_db()
