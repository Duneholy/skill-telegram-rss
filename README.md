<div align="center">

<img src="docs/header.png" alt="TELEGRAM-RSS" width="800" />

**Превратите шум Telegram-каналов в чистый, детерминированный список для чтения.**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Agent Skill](https://img.shields.io/badge/Agent-Skill-7c3aed)](SKILL.md)
[![Codex](https://img.shields.io/badge/Codex-compatible-111827)](SKILL.md)
[![Claude Code](https://img.shields.io/badge/Claude_Code-compatible-8b5cf6)](SKILL.md)

<br>

> *"Создавайте дайджесты без мусора, рекламы и повторов."*

</div>

## Что это такое

`telegram-rss` — это навык (скилл) для агента, который обрабатывает сырые экспорты Telegram-каналов или RSS-ленты и с помощью вашего агента генерирует строго структурированный текстовый дайджест. В нём используется механизм защиты от повторов и скоринг по ключевым словам, чтобы вы видели только самый свежий и релевантный контент.

## Как это работает

Скилл опирается на строгий протокол:

1. **Исполнение**: Агент запускает скрипт `telegram_rss_digest.py`, который читает данные из предварительно заполненного файла `digest_plain.txt`.
2. **Фильтрация**: Скрипт фильтрует посты на основе настроенных вами ключевых слов, штрафует рекламу/спам и применяет период охлаждения (`sent_state.json`), чтобы вы не видели один и тот же пост дважды.
3. **Генерация Вывода**: Агент получает отфильтрованный JSON-вывод и форматирует его строго в нумерованный текстовый список с важными ссылками и краткими выжимками, полностью игнорируя HTML или лишнюю болтовню.

## Установка

Клонируйте этот репозиторий в папку со скиллами вашего агента:

```bash
# Codex
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
git clone https://github.com/Duneholy/telegram-rss.git \
  "${CODEX_HOME:-$HOME/.codex}/skills/telegram-rss"

# Claude Code
mkdir -p "$HOME/.claude/skills"
git clone https://github.com/Duneholy/telegram-rss.git \
  "$HOME/.claude/skills/telegram-rss"
```

## Настройка

Для работы этого скилла вам нужно заполнить файл `scripts/digest_plain.txt` данными из вашей ленты Telegram. Вы можете использовать любой внешний RSS-скрапер или утилиту для экспорта из Telegram.

Ожидаемый формат в `scripts/digest_plain.txt`:

```text
1. [Имя Канала] Заголовок Поста
Краткое содержание поста здесь
https://t.me/channel/123

2. [Другой Канал] Другой Заголовок
Содержание другого поста
https://t.me/another/456
```

**Конфигурация**: Откройте файл `scripts/telegram_rss_digest.py` и заполните список `KEYWORDS` темами, которые вас интересуют, чтобы повысить их приоритет в дайджесте.

## Использование

Вызовите скилл в интерфейсе вашего агента:

```text
/telegram-rss
```

Агент прочитает дайджест, отфильтрует его, обновит состояние и выведет 10 самых релевантных постов.

## Лицензия

MIT - смотрите файл [LICENSE](LICENSE).

## Авторы

Создано [Yury Mikhno](https://github.com/Duneholy).
