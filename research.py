#!/usr/bin/env python3
"""Jalankan riset berita 24 jam terakhir lewat Claude Code headless (`claude -p`).

PENTING soal autentikasi: script ini TIDAK memanggil Anthropic API secara
langsung dan TIDAK butuh ANTHROPIC_API_KEY. Ia menjalankan binary CLI `claude`
di mode headless (-p / --print), yang otomatis memakai kredensial dari
langganan Claude Pro/Max lewat env var CLAUDE_CODE_OAUTH_TOKEN (long-lived
OAuth token, dibuat sekali lewat `claude setup-token`) atau sesi login lokal
yang sudah ada. Web search dilakukan oleh tool bawaan Claude Code (WebSearch),
bukan API call terpisah.
"""
import subprocess
import sys

RESEARCH_PROMPT = """Kamu adalah asisten riset berita harian. Gunakan tool web search untuk mencari berita PALING BARU (dalam 24 jam terakhir dari sekarang) untuk 3 topik berikut:

1. Teknologi & AI
2. Cryptocurrency
3. Finance / pasar global (saham, indeks, makroekonomi)

Untuk SETIAP topik, pilih 3-5 berita terpenting/paling berdampak dalam 24 jam terakhir. Untuk tiap berita, tulis:
- Judul berita
- Ringkasan 2-3 kalimat inti dalam Bahasa Indonesia (terjemahkan/simpulkan walau sumber berbahasa Inggris)
- Link sumber asli (URL hasil pencarian, harus valid)

Format output PERSIS seperti pola berikut, siap kirim langsung ke Telegram (Markdown legacy Telegram: *bold* untuk bold, [teks](url) untuk link; JANGAN pakai heading markdown #, JANGAN pakai tabel, JANGAN pakai code block):

📊 *RISET BERITA HARIAN*

🤖 *TEKNOLOGI & AI*

1. *Judul berita pertama*
Ringkasan dua sampai tiga kalimat inti.
🔗 https://link-sumber-asli.com

2. *Judul berita kedua*
Ringkasan dua sampai tiga kalimat inti.
🔗 https://link-sumber-asli.com

💰 *CRYPTOCURRENCY*

(format sama seperti di atas, 3-5 berita)

📈 *FINANCE & PASAR GLOBAL*

(format sama seperti di atas, 3-5 berita)

Aturan penting:
- Semua ringkasan WAJIB Bahasa Indonesia yang natural.
- Prioritaskan berita yang benar-benar baru (24 jam terakhir) dan berdampak besar.
- Link harus link asli dari hasil pencarian, jangan dikarang.
- Jangan tambahkan kalimat pembuka atau penutup di luar format di atas (misal jangan tulis "Berikut hasil riset saya").
- Jangan gunakan tanda * atau _ di dalam judul/ringkasan kecuali untuk formatting bold yang dimaksud, supaya tidak merusak parsing Markdown Telegram.
"""


def run_research(timeout=900):
    """Jalankan `claude -p` headless dengan WebSearch dan kembalikan teks hasil riset."""
    cmd = [
        "claude", "-p", RESEARCH_PROMPT,
        "--output-format", "text",
        "--permission-mode", "bypassPermissions",
        "--tools", "WebSearch",
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if result.returncode != 0:
        raise RuntimeError(
            f"claude -p gagal (exit code {result.returncode}): {result.stderr.strip()}"
        )
    output = result.stdout.strip()
    if not output:
        raise RuntimeError("claude -p tidak menghasilkan output apa pun.")

    # Kadang model menyelipkan kalimat pembuka sebelum format yang diminta.
    # Potong semua teks sebelum penanda awal format yang kita minta.
    marker = "📊 *RISET BERITA HARIAN*"
    idx = output.find(marker)
    if idx > 0:
        output = output[idx:]

    return output


if __name__ == "__main__":
    try:
        text = run_research()
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
    print(text)
