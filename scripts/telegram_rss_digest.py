#!/usr/bin/env python3
"""
Deterministic digest builder for telegram-rss skill.
Reads digest_plain.txt, applies anti-repeat logic, updates sent_state.json.

Usage:
  python telegram_rss_digest.py           # outputs JSON for LLM formatting
  python telegram_rss_digest.py --commit  # also writes sent_state.json

The LLM (telegram-rss skill) receives JSON and generates headlines/descriptions.
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

# Paths relative to the script directory
ROOT = Path(__file__).resolve().parent
DIGEST_PATH = ROOT / "digest_plain.txt"
STATE_PATH = ROOT / "sent_state.json"

# USER CONFIGURATION:
# Add your target keywords here. The script will score items higher if they contain these keywords.
KEYWORDS = [
    # "ai", "machine learning", "startup", "finance"
]

MAX_ITEMS = 10
MAX_PER_CHANNEL = 2
COOLDOWN_HOURS = 48


@dataclass
class Item:
    idx: int
    channel: str
    title: str
    desc: str
    link: str


def iso_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def parse_iso(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)


def load_state(path: Path) -> tuple[dict[str, dict], str]:
    if not path.exists():
        path.write_text("{}\n", encoding="utf-8")
        return {}, "CREATED"
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        raise SystemExit("STATE_CORRUPTED: sent_state.json is not valid JSON")
    if not isinstance(raw, dict):
        raise SystemExit("STATE_CORRUPTED: sent_state.json must be JSON object")
    out: dict[str, dict] = {}
    for k, v in raw.items():
        if not isinstance(v, dict):
            continue
        out[str(k)] = {
            "last_sent_at": str(v.get("last_sent_at", "")),
            "sent_count": int(v.get("sent_count", 0) or 0),
        }
    return out, "OK"


def load_digest(path: Path) -> list[Item]:
    if not path.exists():
        raise SystemExit("DIGEST_MISSING: digest_plain.txt not found")
    text = path.read_text(encoding="utf-8").strip()
    if not text or text == "NO_POSTS":
        return []

    lines = text.splitlines()
    items: list[Item] = []
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i].strip()
        m = re.match(r"^(\d+)\.\s+\[(.+?)\]\s+(.+)$", line)
        if not m:
            i += 1
            continue
        idx = int(m.group(1))
        channel = m.group(2).strip()
        title = m.group(3).strip()
        desc = lines[i + 1].strip() if i + 1 < n else ""
        link = lines[i + 2].strip() if i + 2 < n else ""
        if not link.startswith("https://t.me/"):
            i += 1
            continue
        items.append(Item(idx=idx, channel=channel, title=title, desc=desc, link=link))
        i += 4
    return items


def interest_score(item: Item, keywords: list[str]) -> int:
    if not keywords:
        return 0
        
    blob = f"{item.title} {item.desc}".lower()
    score = 0
    for kw in keywords:
        if kw.lower() in blob:
            score += 1
    ad_markers = ["реклама", "промокод", "скидк", "подписывайт", "курс", "вебинар"]
    if any(x in blob for x in ad_markers):
        score -= 4
    return max(-4, min(5, score))


def freshness_bonus(item: Item) -> int:
    # digest sorted by freshness; smaller idx -> fresher
    if item.idx <= 20:
        return 30
    if item.idx <= 45:
        return 20
    if item.idx <= 70:
        return 10
    return 0


def select_items(
    items: list[Item],
    state: dict[str, dict],
    keywords: list[str],
) -> list[dict]:
    now = datetime.now(timezone.utc)
    scored: list[tuple[int, Item]] = []
    for it in items:
        rec = state.get(it.link, {})
        sent_count = int(rec.get("sent_count", 0) or 0)
        last_sent_at = rec.get("last_sent_at") or ""
        if last_sent_at:
            try:
                if now - parse_iso(last_sent_at) < timedelta(hours=COOLDOWN_HOURS):
                    continue
            except ValueError:
                pass
        novelty_bonus = 40 if it.link not in state else 0
        repeat_penalty = sent_count * 25
        score = interest_score(it, keywords) + freshness_bonus(it) + novelty_bonus - repeat_penalty
        scored.append((score, it))

    scored.sort(key=lambda x: x[0], reverse=True)

    selected: list[dict] = []
    ch_count: Counter[str] = Counter()
    for score, it in scored:
        if ch_count[it.channel] >= MAX_PER_CHANNEL:
            continue
        selected.append({
            "channel": it.channel,
            "original_title": it.title,
            "text": it.desc,
            "link": it.link,
            "score": score,
        })
        ch_count[it.channel] += 1
        if len(selected) >= MAX_ITEMS:
            break
    return selected


def commit_state(selected: list[dict], state: dict[str, dict]) -> None:
    now_iso = iso_now()
    for item in selected:
        link = item["link"]
        rec = state.get(link, {"sent_count": 0, "last_sent_at": ""})
        rec["sent_count"] = int(rec.get("sent_count", 0) or 0) + 1
        rec["last_sent_at"] = now_iso
        state[link] = rec
    STATE_PATH.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    do_commit = "--commit" in sys.argv

    items = load_digest(DIGEST_PATH)
    mtime_iso = datetime.fromtimestamp(DIGEST_PATH.stat().st_mtime, timezone.utc).replace(microsecond=0).isoformat()

    state, state_status = load_state(STATE_PATH)
    
    # Load keywords from config
    keywords = KEYWORDS

    if not items:
        result = {
            "status": "NO_POSTS",
            "source_check": mtime_iso,
            "state_check": state_status,
            "selected": [],
        }
        sys.stdout.buffer.write(
            (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        )
        return 0

    selected = select_items(items, state, keywords)

    if not selected:
        result = {
            "status": "ALL_IN_COOLDOWN",
            "source_check": mtime_iso,
            "state_check": state_status,
            "selected": [],
        }
        sys.stdout.buffer.write(
            (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        )
        return 0

    if do_commit:
        commit_state(selected, state)
        state_status = "OK_WRITTEN"

    result = {
        "status": "OK",
        "source_check": mtime_iso,
        "state_check": state_status,
        "commit": do_commit,
        "selected": selected,
    }
    sys.stdout.buffer.write(
        (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
