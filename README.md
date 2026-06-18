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

## Описание скилла

`telegram-rss` — это навык (скилл) для агента, который парсит публичные Telegram-каналы и генерирует строго структурированный текстовый дайджест. В нём используется механизм защиты от повторов и скоринг по ключевым словам, чтобы вы видели только самый свежий и релевантный контент.

Скилл состоит из двух частей:
1. **Агрегатор (`aggregator.py`)**: Фоновый скрипт, который парсит телеграм-каналы и собирает все посты в текстовый файл (`digest_plain.txt`).
2. **Анализатор (`telegram_rss_digest.py` + `SKILL.md`)**: Скрипт, который фильтрует собранные данные по ключевым словам, удаляет рекламу, запоминает то, что вы уже читали (`sent_state.json`), и выдает готовую подборку через вашего ИИ-агента.

## Как это работает

1. **Фоновый сбор**: Вы настраиваете автозапуск `aggregator.py` каждые N часов (через Cron или другим предпочтительным способом). Он обновляет `digest_plain.txt`.
2. **Исполнение**: Когда вы вызываете скилл, агент запускает `telegram_rss_digest.py`.
3. **Фильтрация**: Скрипт фильтрует посты на основе настроенных вами ключевых слов, штрафует рекламу и применяет период охлаждения.
4. **Генерация Вывода**: Агент получает отфильтрованный JSON-вывод и форматирует его строго в нумерованный текстовый список.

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

### 1. Добавление Telegram-каналов
Откройте файл `scripts/aggregator.py`. В начале файла найдите список `CHANNELS` и добавьте ID публичных каналов (то, что идет после `https://t.me/`):
```python
CHANNELS = [
    "premium",
    "techsparks",
    "neurobussines"
]
```

### 2. Настройка ключевых слов
Откройте файл `scripts/telegram_rss_digest.py` и заполните список `KEYWORDS` темами, которые вас интересуют, чтобы повысить их приоритет в дайджесте:
```python
KEYWORDS = [
    "ai", "нейросети", "инвестиции"
]
```

### 3. Настройка автозапуска (Cron)
Чтобы дайджест регулярно обновлялся, настройте запуск `aggregator.py`. Убедитесь, что предварительно установлены зависимости (`pip install requests beautifulsoup4 feedgen`).

**Настройка Cron (Linux / macOS):**
Запускать каждые 4 часа:
```bash
0 */4 * * * /path/to/python3 /path/to/skills/telegram-rss/scripts/aggregator.py
```

## Использование

Вызовите скилл в интерфейсе вашего агента:

```text
/telegram-rss
```

Агент прочитает локальный дайджест, отфильтрует его, обновит состояние и выведет самые релевантные посты.

## Лицензия

MIT - смотрите файл [LICENSE](LICENSE).

## Авторы

Создано [Yury Mikhno](https://github.com/Duneholy).
