#!/usr/bin/env python3
"""Ambil chat ID Telegram dari update terbaru bot (untuk setup awal).

Kirim pesan apa saja ke bot Telegram kamu dulu, baru jalankan script ini.
Butuh env var TELEGRAM_BOT_TOKEN.
"""
import os
import sys
import urllib.request
import json


def main():
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        print("ERROR: env var TELEGRAM_BOT_TOKEN belum diset.", file=sys.stderr)
        sys.exit(1)

    url = f"https://api.telegram.org/bot{token}/getUpdates"
    try:
        with urllib.request.urlopen(url, timeout=15) as resp:
            data = json.load(resp)
    except Exception as e:
        print(f"ERROR: gagal memanggil Telegram API: {e}", file=sys.stderr)
        sys.exit(1)

    if not data.get("ok"):
        print(f"ERROR: Telegram API balas error: {data}", file=sys.stderr)
        sys.exit(1)

    results = data.get("result", [])
    if not results:
        print(
            "Belum ada update. Kirim dulu pesan apa saja (misal: /start) ke "
            "bot kamu di Telegram, lalu jalankan script ini lagi."
        )
        return

    seen = {}
    for update in results:
        msg = update.get("message") or update.get("channel_post")
        if not msg:
            continue
        chat = msg.get("chat", {})
        chat_id = chat.get("id")
        if chat_id is None:
            continue
        seen[chat_id] = {
            "type": chat.get("type"),
            "title": chat.get("title") or chat.get("username") or chat.get("first_name"),
        }

    if not seen:
        print("Tidak ada chat ID yang ditemukan di update terakhir.")
        return

    print("Chat ID yang ditemukan:")
    for chat_id, info in seen.items():
        print(f"  chat_id={chat_id}  type={info['type']}  name={info['title']}")


if __name__ == "__main__":
    main()
