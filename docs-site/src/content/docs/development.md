---
title: Окружение разработки
description: Настройка окружения разработки для провайдера Yandex Music
---


## Требования

- Python 3.14+
- [uv](https://docs.astral.sh/uv/) — `curl -LsSf https://astral.sh/uv/install.sh | sh`
- ffmpeg 6.1+ (для интеграционных тестов MA)
  - macOS: `brew install ffmpeg`
  - Ubuntu: `sudo apt-get install ffmpeg`
- Docker — опционально, для локального запуска MA (см. [Docker](dev-docker.md))

## Установка

```bash
./scripts/setup.sh
```

Перезапускайте после `git pull` — версия моделей MA может измениться.

## Запуск тестов

```bash
# Unit-тесты (без MA-сервера)
uv run pytest tests/ -m "not integration"

# Полный набор тестов
uv run pytest tests/

# С отчётом покрытия
uv run pytest tests/ --cov=provider/ --cov-report=html
```

## Именование веток

```
feature/<описание>    # новый функционал
fix/<описание>        # исправления багов
chore/<описание>      # обслуживание
```

`<описание>` — kebab-case, 2–4 слова.

## Жизненный цикл feature-ветки

```bash
git checkout dev && git pull
git checkout -b feature/my-feature

# разработка + тесты
uv run pytest tests/
pre-commit run --all-files

# PR: feature/* → dev
git push origin feature/my-feature
gh pr create --base dev
```

## Запуск dev-сервера

```bash
docker compose -f docker-compose.dev.yml up
# UI: http://localhost:8095
```

Подробнее о локальном окружении — на странице [Docker](dev-docker.md).

## Conventional Commits

```
feat: add feature X
fix: fix bug Y
chore: update dependencies
test: add test for Z
```

## Процесс релиза

1. Изменения попадают в `dev` через PR; `VERSION` и запись в `CHANGELOG.md` обновляет мейнтейнер.
2. Пайплайн релиза создаёт тег и публикует GitHub Release.
3. Общие workflow синхронизируют релиз в сервер и форк и готовят отправку upstream.

## Shared Workspace (мульти-провайдер)

Для одновременной разработки нескольких провайдеров с общим MA-сервером:

```bash
# В репозитории ma-provider-tools:
python3 scripts/dev-workspace.py init --dir ~/ma-workspace --all

# Добавить конкретный провайдер в существующий workspace:
python3 scripts/dev-workspace.py add yandex_music

# Подключить текущий репозиторий к workspace:
./scripts/setup.sh --workspace ~/ma-workspace

# Обновить всё до последних версий:
python3 scripts/dev-workspace.py update --dir ~/ma-workspace

# Запустить MA-сервер:
python3 scripts/dev-workspace.py run --dir ~/ma-workspace

# Статус workspace:
python3 scripts/dev-workspace.py status --dir ~/ma-workspace
```

Workspace использует официальный `music-assistant/server@dev` и общий `.venv` с Python 3.14. Существующие checkout и окружения переиспользуются; старый workspace нужно обновить отдельно.
Каждый провайдер подключается через симлинк в `ma-server/music_assistant/providers/`.
