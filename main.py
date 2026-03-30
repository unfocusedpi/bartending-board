"""
main.py
Entry point for the Bartending Daily Brief system.
Run manually or via Windows Task Scheduler at 10 AM.

Usage:
    python main.py
"""

import logging
import os
import sys
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

# Load .env before importing anything that reads env vars
load_dotenv()

from config import BRIEFS_DIR, LOGS_DIR, SECTIONS
from data_fetcher import fetch_all_articles
from content_formatter import format_all_sections
from pdf_generator import generate_pdf
from notifier import send_notification, open_pdf


def setup_logging(log_dir: Path, today_str: str):
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / f"briefing_{today_str}.log"
    # Use utf-8 for the log file; ascii-safe for the console (Windows cp1252 safe)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(
        logging.Formatter("%(asctime)s  %(levelname)-8s  %(message)s")
    )
    console_handler.stream = open(sys.stdout.fileno(), mode="w",
                                  encoding="utf-8", errors="replace",
                                  closefd=False)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s  %(levelname)-8s  %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            console_handler,
        ],
    )


def main():
    now = datetime.now()
    date_filename = now.strftime("%Y-%m-%d")                         # e.g. 2026-02-20
    date_display  = f"{now.day} {now.strftime('%B %Y')}"             # e.g. 20 February 2026

    setup_logging(LOGS_DIR, date_filename)
    logger = logging.getLogger(__name__)
    logger.info("=== Bartending Daily Brief — %s ===", date_display)

    BRIEFS_DIR.mkdir(parents=True, exist_ok=True)
    output_pdf = str(BRIEFS_DIR / f"{date_filename}.pdf")

    news_api_key = os.getenv("NEWS_API_KEY")
    if not news_api_key or news_api_key == "YOUR_NEWSAPI_KEY_HERE":
        logger.warning(
            "NEWS_API_KEY not set in .env — will use RSS feeds only. "
            "Sign up free at https://newsapi.org to enable NewsAPI."
        )
        news_api_key = None

    # ── Fetch raw articles for all 4 sections ──────────────────────────────
    raw: dict = {}
    for section in SECTIONS:
        key = section["key"]
        logger.info("Fetching articles for section: %s", key)
        raw[key] = fetch_all_articles(key, news_api_key)
        logger.info("  -> %d articles found", len(raw[key]))

    # ── Format (trim + clean) ───────────────────────────────────────────────
    formatted = format_all_sections(raw)

    # ── Generate PDF ────────────────────────────────────────────────────────
    logger.info("Generating PDF -> %s", output_pdf)
    try:
        generate_pdf(formatted, output_pdf, date_display)
    except PermissionError:
        # PDF is open in a viewer; save under a temp name instead
        alt_path = output_pdf.replace(".pdf", "_new.pdf")
        logger.warning("PDF is open in another app. Saving as: %s", alt_path)
        generate_pdf(formatted, alt_path, date_display)
        output_pdf = alt_path

    # ── Notify + open ───────────────────────────────────────────────────────
    send_notification(output_pdf, date_display)
    open_pdf(output_pdf)

    logger.info("Done. Brief saved to: %s", output_pdf)


if __name__ == "__main__":
    main()
