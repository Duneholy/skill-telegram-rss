---
name: telegram-rss
description: Strict digest protocol. No HTML. No improvisation.
---

# telegram-rss

Protocol in this file has priority over SOUL/style.

## Execute exactly these commands (exec tool)
1) `python3 ./scripts/telegram_rss_digest.py --commit`
2) `stat ./scripts/digest_plain.txt`

Do not use other python/interpreters/paths.
Do not read `digest_plain.txt` directly.
Do not use memory instead of command output.
Do not chain commands with &&; run STEP 1 and STEP 2 as separate exec calls.

## Validation
- Parse JSON from step 1.
- Continue only if `status == "OK"` and `selected` is non-empty.
- If `status != "OK"`: return status and stop.

## Output format (strict)
- Output all items from `selected` (target: 10; if less, output all without inventing).
- Numbered list only: `1.` ... `N.`
- No sections/categories.
- No HTML.
- For each item:
  - `N. <emoji> **Короткий заголовок**`
  - `Почему важно: ...`
  - `Ссылка: https://t.me/...`
- Always include `Ссылка:` for every item.
- Escape `_` in links as `\_`.

## Footer (required, exactly)
`SOURCE_CHECK: <source_check_from_json> | AGGREGATOR_RUN: NO`
`STATE_CHECK: sent_state.json=<state_check_from_json>`
`FS_MTIME: <digest_plain_mtime_iso>`
