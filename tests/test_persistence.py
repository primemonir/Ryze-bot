#!/usr/bin/env python3
"""Session persistence tests: redeploy (wiped filesystem) must not lose logins.

Stubs telebot/flask/requests, imports bot.py against a temp DATA_DIR,
saves a logged-in user + SIM + channel, captures the Gist snapshot payload,
wipes the data dir (simulating a Railway redeploy), re-imports fresh and
restores from the snapshot. Also checks RAILWAY_VOLUME_MOUNT_PATH wins.
Run: python3 tests/test_persistence.py
"""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def stub_modules():
    telebot = types.ModuleType("telebot")

    class FakeBot:
        def __init__(self, *a, **k):
            pass

        def message_handler(self, *a, **k):
            return lambda f: f

        def callback_query_handler(self, *a, **k):
            return lambda f: f

        def __getattr__(self, name):
            return lambda *a, **k: None

    telebot.TeleBot = FakeBot
    telebot.types = types.ModuleType("telebot.types")

    class _Markup:
        def __init__(self, *a, **k):
            pass

        def row(self, *a, **k):
            pass

        def add(self, *a, **k):
            pass

    class _Button:
        def __init__(self, *a, **k):
            pass

    telebot.types.InlineKeyboardMarkup = _Markup
    telebot.types.InlineKeyboardButton = _Button
    telebot.types.BotCommand = _Button
    telebot.types.BotCommandScopeChat = _Button
    telebot.types.BotCommandScopeDefault = _Button
    sys.modules["telebot"] = telebot
    sys.modules["telebot.types"] = telebot.types

    flask = types.ModuleType("flask")

    class FakeFlask:
        def __init__(self, *a, **k):
            pass

        def route(self, *a, **k):
            return lambda f: f

    flask.Flask = FakeFlask
    flask.request = types.SimpleNamespace(args={}, headers={}, get_json=lambda: {})
    sys.modules["flask"] = flask

    requests = types.ModuleType("requests")
    requests.get = lambda *a, **k: types.SimpleNamespace(status_code=404, json=lambda: {})
    requests.post = lambda *a, **k: types.SimpleNamespace(status_code=404, json=lambda: {})
    requests.patch = lambda *a, **k: types.SimpleNamespace(status_code=404, json=lambda: {})
    sys.modules["requests"] = requests
    return requests


def import_bot(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, "bot.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    requests = stub_modules()
    tmp = tempfile.mkdtemp(prefix="ryze-persist-test-")
    os.environ["BOT_TOKEN"] = "test-token"
    os.environ["DATA_DIR"] = tmp
    os.environ.pop("GITHUB_TOKEN", None)
    os.environ.pop("GIST_ID", None)
    os.environ.pop("RAILWAY_VOLUME_MOUNT_PATH", None)

    bot = import_bot("bot_a")
    assert bot.DATA_DIR == tmp, bot.DATA_DIR
    assert bot.ON_PERSISTENT_VOLUME is False

    # Simulate a user completing OTP login.
    bot.save_user(111, msisdn="8801000000000", access_token="AT-1",
                  refresh_token="RT-1", session_status="active",
                  first_name="Test", username="testuser")
    bot.add_required_channel("@testchannel", "Test Channel")
    with bot.db_lock:
        conn = bot.get_db()
        conn.execute(
            "INSERT OR REPLACE INTO cached_spin_rules (msisdn, rule_name, rule_id) "
            "VALUES (?, ?, ?)", ("8801000000000", "daily", "rule-1"))
        conn.commit()
        conn.close()

    # Capture the cloud snapshot exactly as the Gist push would send it.
    captured = {}

    def fake_patch(url, json=None, headers=None, timeout=None):
        captured["url"] = url
        captured["payload"] = globals()["json"].loads(json["files"]["ryze_cloud_db.json"]["content"])
        return types.SimpleNamespace(status_code=200)

    bot.GITHUB_TOKEN = "test-gist-token"
    bot._gist_id_cache = "testgist123"
    requests.patch = fake_patch
    bot._do_cloud_push_once()
    payload = captured["payload"]
    assert payload["users"]["111"]["access_token"] == "AT-1"
    assert any(c["chat_id"] == "@testchannel" for c in payload["required_channels"]), \
        "required_channels missing from snapshot"
    print("PASS snapshot contains user session + required_channels")

    # Snapshot must cover EVERY table, with row counts + checksum.
    expected_tables = {"users", "sim_accounts", "bot_settings", "access_whitelist",
                       "required_channels", "daily_claim_records",
                       "expired_session_alerts", "cached_spin_rules"}
    assert set(payload["snapshot_tables"]) == expected_tables, payload["snapshot_tables"]
    for table in expected_tables:
        assert table in payload, f"{table} missing from snapshot"
        assert payload["row_counts"][table] >= 0
    assert any(r["rule_id"] == "rule-1" for r in payload["cached_spin_rules"])
    ok, reason = bot._validate_snapshot(payload)
    assert ok, reason
    # Local backup file holds the full snapshot; load_backup_users unwraps it.
    assert bot.load_backup_users()["111"]["access_token"] == "AT-1"
    print("PASS snapshot covers all 8 tables + checksum + local backup unwrap")

    # Backup failure is reported (False + counter), success resets it.
    requests.patch = lambda *a, **k: types.SimpleNamespace(status_code=500)
    assert bot._do_cloud_push_once() is False
    assert bot._cloud_backup_failures == 1
    requests.patch = fake_patch
    assert bot._do_cloud_push_once() is True
    assert bot._cloud_backup_failures == 0
    payload = captured["payload"]
    print("PASS backup failure logged/counted, success resets counter")

    # Periodic worker triggers backups on its timer.
    triggers = []
    real_trigger = bot.trigger_cloud_backup_async
    bot.trigger_cloud_backup_async = lambda: triggers.append(1)
    bot._periodic_cloud_backup_worker(interval=0.01, max_runs=3)
    bot.trigger_cloud_backup_async = real_trigger
    assert len(triggers) == 3, triggers
    print("PASS periodic auto-backup worker triggers on interval")

    # Simulate Railway redeploy: filesystem wiped, fresh container.
    shutil.rmtree(tmp)
    os.makedirs(tmp)
    bot2 = import_bot("bot_b")
    assert bot2.get_user(111) is None, "fresh DB should be empty before restore"

    assert bot2._restore_data_into_db(payload) is True
    user = bot2.get_user(111)
    assert user and user["access_token"] == "AT-1" and user["refresh_token"] == "RT-1", user
    channels = [c["chat_id"] for c in bot2.get_required_channels()]
    assert "@testchannel" in channels, channels
    with bot2.db_lock:
        conn = bot2.get_db()
        row = conn.execute("SELECT rule_id FROM cached_spin_rules WHERE msisdn = ?",
                           ("8801000000000",)).fetchone()
        conn.close()
    assert row and row[0] == "rule-1", row
    print("PASS session + channel + spin rules restored after redeploy wipe (no OTP re-login)")

    # Tampered/corrupt snapshot (checksum mismatch) is rejected, DB untouched.
    tampered = json.loads(json.dumps(payload))
    tampered["users"]["111"]["access_token"] = "AT-EVIL"
    assert bot2._restore_data_into_db(tampered) is False
    assert bot2.get_user(111)["access_token"] == "AT-1"
    print("PASS tampered snapshot rejected by checksum, DB unchanged")

    # Empty gist must not wipe local backup / DB.
    bot2.GITHUB_TOKEN = "test-gist-token"
    bot2._gist_id_cache = "emptygist"
    requests.get = lambda *a, **k: types.SimpleNamespace(
        status_code=200,
        json=lambda: {"files": {"ryze_cloud_db.json": {"content": "{}"}}})
    bot2.cloud_pull_database()
    assert bot2.get_user(111)["access_token"] == "AT-1"
    print("PASS empty Gist does not wipe local sessions")

    # RAILWAY_VOLUME_MOUNT_PATH takes precedence over DATA_DIR.
    vol = tempfile.mkdtemp(prefix="ryze-volume-")
    code = (
        "import os,sys,types;"
        "sys.path.insert(0, %r);"
        "exec(open(%r).read().split('# ================= DATABASE')[0])"
    )
    # Simpler: run this same file in a child with env set and a marker.
    env = dict(os.environ, RAILWAY_VOLUME_MOUNT_PATH=vol, DATA_DIR="/nonexistent-ephemeral",
               RYZE_TEST_VOLUME_ONLY="1")
    out = subprocess.run([sys.executable, os.path.abspath(__file__)],
                         env=env, capture_output=True, text=True)
    assert "VOLUME_OK" in out.stdout, out.stdout + out.stderr
    print("PASS RAILWAY_VOLUME_MOUNT_PATH wins over DATA_DIR")
    print("ALL PASS")


if __name__ == "__main__":
    if os.environ.get("RYZE_TEST_VOLUME_ONLY"):
        stub_modules()
        os.environ["BOT_TOKEN"] = "test-token"
        bot = import_bot("bot_vol")
        assert bot.DATA_DIR == os.environ["RAILWAY_VOLUME_MOUNT_PATH"], bot.DATA_DIR
        assert bot.ON_PERSISTENT_VOLUME is True
        print("VOLUME_OK")
    else:
        main()
