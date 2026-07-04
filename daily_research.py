#!/usr/bin/env python3
"""Entrypoint harian: jalankan riset berita via Claude Code lalu kirim ke Telegram.

Dipanggil oleh GitHub Actions workflow (.github/workflows/daily-research.yml)
atau manual lewat: python3 daily_research.py

Env var yang dibutuhkan:
  CLAUDE_CODE_OAUTH_TOKEN  - token OAuth langganan Claude Pro/Max (dibaca otomatis
                             oleh CLI `claude`, tidak dipakai langsung di script ini)
  TELEGRAM_BOT_TOKEN       - token bot Telegram
  TELEGRAM_CHAT_ID         - chat ID tujuan pengiriman
"""
import sys

from research import run_research
from send_telegram import send_message


def main():
    print("[1/2] Menjalankan riset berita via claude -p ...", file=sys.stderr)
    try:
        report = run_research()
    except Exception as e:
        print(f"ERROR saat riset: {e}", file=sys.stderr)
        sys.exit(1)

    print(f"[1/2] Riset selesai, panjang teks: {len(report)} karakter.", file=sys.stderr)

    print("[2/2] Mengirim hasil ke Telegram ...", file=sys.stderr)
    try:
        send_message(report)
    except Exception as e:
        print(f"ERROR saat kirim ke Telegram: {e}", file=sys.stderr)
        sys.exit(1)

    print("[2/2] Selesai, riset harian terkirim.", file=sys.stderr)


if __name__ == "__main__":
    main()
