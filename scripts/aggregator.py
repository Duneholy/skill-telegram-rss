"""
Агрегатор публичных постов t.me/s/<channel> -> RSS + plain-text дайджест.
Задача скрипта: собрать последние посты из каналов и сохранить локально.
Логика анти-повторов должна жить на этапе выдачи (в telegram-rss skill).
"""

from __future__ import annotations

import html
import os
import re
import time
from datetime import datetime, timezone
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from feedgen.feed import FeedGenerator

# Добавьте ID нужных вам публичных телеграм-каналов (без https://t.me/)
CHANNELS = [
    # "premium",
    # "techsparks",
    # "neurobussines"
]

OUT_DIR = Path(__file__).resolve().parent
RSS_PATH = OUT_DIR / "feed.xml"
PLAIN_DIGEST_PATH = OUT_DIR / "digest_plain.txt"
MAX_DIGEST_ITEMS = int((os.environ.get("RSS_MAX_DIGEST_ITEMS") or "120"))

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
}


def strip_telegram_html_to_plain(raw: str) -> str:
    if not raw:
        return ""
    s = BeautifulSoup(raw, "html.parser").get_text(separator=" ")
    s = html.unescape(s)
    s = re.sub(r"[\t\r\f\v]+", " ", s)
    s = re.sub(r"\n+", " ", s)
    s = re.sub(r" +", " ", s).strip()
    return s


def parse_tg_channel(channel_name: str) -> list[dict]:
    url = f"https://t.me/s/{channel_name}"
    try:
        response = requests.get(url, headers=HEADERS, timeout=15)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        messages = soup.find_all("div", class_="tgme_widget_message")
        if not messages:
            return []

        recent_messages = messages[-3:]
        items: list[dict] = []

        for msg in recent_messages:
            text_el = msg.find("div", class_="tgme_widget_message_text")
            if not text_el:
                continue

            text = strip_telegram_html_to_plain(text_el.get_text(separator=" "))
            if not text:
                continue

            date_el = msg.find("time", class_="time") or msg.find(
                "time", attrs={"datetime": True}
            )
            date_str = (
                date_el.get("datetime")
                if date_el and date_el.get("datetime")
                else datetime.now(timezone.utc).isoformat()
            )

            link_el = msg.find("a", class_="tgme_widget_message_date")
            if not link_el or not link_el.get("href"):
                continue
            link = link_el["href"].strip()

            title_one_line = text.replace("\n", " ")
            if len(title_one_line) > 80:
                title_one_line = title_one_line[:77] + "..."
            title = f"[{channel_name}] {title_one_line}"

            items.append(
                {
                    "title": title,
                    "description": text,
                    "link": link,
                    "date": date_str,
                    "author": channel_name,
                }
            )
        return items
    except Exception as e:
        print(f"Error parsing {channel_name}: {e}")
        return []


def generate_rss() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    fg = FeedGenerator()
    fg.id("http://picoclaw.rss/my-tg-feed")
    fg.title("My Custom AI & PM Feed")
    fg.author({"name": "PicoClaw Aggregator"})
    fg.link(href="http://picoclaw.rss", rel="alternate")
    fg.language("ru")
    fg.description("Aggregated feed from selected Telegram channels (plain text)")

    all_items: list[dict] = []
    for channel in CHANNELS:
        print(f"Fetching {channel}...")
        all_items.extend(parse_tg_channel(channel))
        time.sleep(1)

    all_items.sort(key=lambda x: x["date"], reverse=True)

    # RSS и digest по актуальному срезу (до MAX_DIGEST_ITEMS)
    top_items = all_items[:MAX_DIGEST_ITEMS]

    for item in top_items:
        fe = fg.add_entry()
        fe.id(item["link"])
        fe.title(item["title"])
        fe.description(item["description"])
        fe.link(href=item["link"])
        fe.published(item["date"])

    fg.rss_file(str(RSS_PATH))
    print(f"Feed written: {RSS_PATH}")
    print(f"Items in digest: {len(top_items)} (all scraped: {len(all_items)})")

    lines: list[str] = []
    for i, item in enumerate(top_items, 1):
        excerpt = item["description"][:400]
        suffix = "…" if len(item["description"]) > 400 else ""
        lines.append(f"{i}. {item['title']}")
        lines.append(f"   {excerpt}{suffix}")
        lines.append(f"   {item['link']}")
        lines.append("")

    digest_text = "\n".join(lines).strip()
    if digest_text:
        digest_text += "\n"
    else:
        digest_text = "NO_POSTS\n"

    PLAIN_DIGEST_PATH.write_text(digest_text, encoding="utf-8")
    print(f"Plain digest written: {PLAIN_DIGEST_PATH}")


if __name__ == "__main__":
    generate_rss()
