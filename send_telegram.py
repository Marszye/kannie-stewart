#!/usr/bin/env python3
"""Kirim teks ke Telegram Bot API. Otomatis dipecah kalau > 4096 karakter.

Butuh env var:
  TELEGRAM_BOT_TOKEN
  TELEGRAM_CHAT_ID
"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

TELEGRAM_MAX_LEN = 4096


def _split_message(text, max_len=TELEGRAM_MAX_LEN):
    """Pecah teks jadi beberapa bagian <= max_len, sebisa mungkin di batas baris."""
    if len(text) <= max_len:
        return [text]

    chunks = []
    remaining = text
    while len(remaining) > max_len:
        cut = remaining.rfind("\n\n", 0, max_len)
        if cut == -1:
            cut = remaining.rfind("\n", 0, max_len)
        if cut == -1:
            cut = max_len
        chunks.append(remaining[:cut].rstrip())
        remaining = remaining[cut:].lstrip("\n")
    if remaining:
        chunks.append(remaining)
    return chunks


def _post(token, payload):
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    data = urllib.parse.urlencode(payload).encode()
    req = urllib.request.Request(url, data=data, method="POST")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def send_message(text, chat_id=None, token=None, parse_mode="Markdown"):
    token = token or os.environ.get("TELEGRAM_BOT_TOKEN")
    chat_id = chat_id or os.environ.get("TELEGRAM_CHAT_ID")
    if not token:
        raise RuntimeError("env var TELEGRAM_BOT_TOKEN belum diset.")
    if not chat_id:
        raise RuntimeError("env var TELEGRAM_CHAT_ID belum diset.")

    chunks = _split_message(text)
    total = len(chunks)

    for i, chunk in enumerate(chunks, 1):
        prefix = f"({i}/{total})\n" if total > 1 else ""
        body = prefix + chunk
        payload = {
            "chat_id": chat_id,
            "text": body,
            "parse_mode": parse_mode,
            "disable_web_page_preview": True,
        }
        try:
            result = _post(token, payload)
        except urllib.error.HTTPError as e:
            err_body = e.read().decode(errors="replace")
            # Fallback: kalau Telegram menolak karena parsing Markdown gagal
            # (entity tidak seimbang dsb), kirim ulang sebagai teks polos.
            if e.code == 400 and "can't parse entities" in err_body.lower():
                payload.pop("parse_mode", None)
                result = _post(token, payload)
            else:
                raise RuntimeError(
                    f"Gagal kirim bagian {i}/{total}: HTTP {e.code} - {err_body}"
                )

        if not result.get("ok"):
            raise RuntimeError(f"Telegram API menolak bagian {i}/{total}: {result}")

        if i < total:
            time.sleep(1)  # hindari rate limit antar-bagian


if __name__ == "__main__":
    text = sys.stdin.read()
    if not text.strip():
        print("ERROR: tidak ada teks di stdin untuk dikirim.", file=sys.stderr)
        sys.exit(1)
    try:
        send_message(text)
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
    print("Terkirim ke Telegram.")
