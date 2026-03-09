# Технологический стек

**Проект:** DayPilot -- AI-планировщик дня
**Дата исследования:** 2026-03-09
**Общая уверенность:** ВЫСОКАЯ

## Рекомендуемый стек

Стек определен пользователем в PROJECT.md. Ниже -- валидация выбора, актуальные версии и дополнительные библиотеки.

---

### Frontend: Next.js + TypeScript + Tailwind CSS

| Технология | Версия | Назначение | Почему |
|------------|--------|------------|--------|
| Next.js | 16.1.x | Фреймворк React | Стабильный Turbopack, React Compiler, App Router -- актуальный стандарт для React-приложений в 2026. Локальный проект не использует SSR/ISR, но App Router дает удобную файловую маршрутизацию и layout-систему |
| React | 19.x | UI-библиотека | Поставляется с Next.js 16. Server Components, use() hook, React Compiler -- все стабильно |
| TypeScript | 5.x | Типизация | Встроенная поддержка в Next.js 16. Строгий режим обязателен |
| Tailwind CSS | 4.2.x | Стилизация | Новый движок (5x быстрее), CSS-first конфигурация вместо tailwind.config.js. Устанавливается одной строкой в CSS |

**Уверенность:** ВЫСОКАЯ -- версии подтверждены через официальные релизы и PyPI/npm.

#### UI-компоненты

| Библиотека | Версия | Назначение | Почему |
|------------|--------|------------|--------|
| shadcn/ui | latest | Компоненты (кнопки, карточки, диалоги, чекбоксы) | Не npm-пакет, а коллекция copy-paste компонентов. Полная совместимость с Next.js 16, React 19, Tailwind v4. Дает готовый UI для задач, заметок, форм без зависимости от внешних пакетов |
| Lucide React | latest | Иконки | Поставляется с shadcn/ui, легковесный набор SVG-иконок |

**Почему shadcn/ui, а не Material UI / Ant Design:** shadcn/ui -- это код в проекте, а не зависимость. Для локального инструмента одного пользователя это идеально: полный контроль, минимальный bundle, нативная поддержка Tailwind v4.

#### Управление состоянием и данными

| Библиотека | Версия | Назначение | Почему |
|------------|--------|------------|--------|
| Zustand | 5.x | Клиентское состояние | ~1KB, простой API. Для локального приложения с минимальным состоянием (текущий день, активные проекты, UI-состояние) -- оптимальный выбор. Проще Redux, мощнее Context |
| TanStack Query | 5.90.x | Запросы к API | Кеширование, автоматические ре-фетчи, loading/error состояния. Избавляет от ручного управления fetch-состояниями для всех запросов к FastAPI |

**Почему Zustand, а не Jotai:** Zustand лучше для централизованного состояния (один store для настроек приложения). Jotai хорош для атомарного состояния -- здесь это избыточно.

**Почему TanStack Query, а не SWR:** TanStack Query имеет более мощный devtools, mutation API и поддержку оптимистичных обновлений -- полезно для отметки задач как выполненных.

#### Работа с датами

| Библиотека | Версия | Назначение | Почему |
|------------|--------|------------|--------|
| date-fns | 4.x | Операции с датами | Tree-shakeable, функциональный подход. Для планировщика дня критично: форматирование дат, расчет "сегодня/завтра", работа с диапазонами |

**Почему не day.js:** date-fns лучше tree-shake'ится в Next.js бандле, не мутирует объекты. Для проекта без тяжелой работы с timezone -- оптимальный выбор.

---

### Backend: Python + FastAPI + SQLite

| Технология | Версия | Назначение | Почему |
|------------|--------|------------|--------|
| Python | 3.12+ | Язык бэкенда | Стабильная версия с полной поддержкой async/await. Python 3.13 тоже подходит, но 3.12 проверен временем |
| FastAPI | 0.135.x | Web-фреймворк | Async из коробки, автогенерация OpenAPI документации, Pydantic-валидация. Стандарт для Python API в 2026 |
| Uvicorn | latest | ASGI-сервер | Стандартный сервер для FastAPI. Устанавливается через `fastapi[standard]` |
| SQLite | встроен | База данных | Встроен в Python, нулевая настройка, файловая БД. Для одного пользователя и локального запуска -- идеальный выбор. Данные хранятся в одном файле |

**Уверенность:** ВЫСОКАЯ -- FastAPI 0.135.1 подтверждена на PyPI (релиз 1 марта 2026).

#### ORM и миграции

| Библиотека | Версия | Назначение | Почему |
|------------|--------|------------|--------|
| SQLAlchemy | 2.0.46 | ORM | Стандарт для Python. Async-поддержка через `sqlalchemy[asyncio]` + `aiosqlite`. Декларативные модели, relationship, типизированные запросы |
| Alembic | 1.18.x | Миграции БД | Единственный зрелый инструмент миграций для SQLAlchemy. Поддерживает batch-операции для SQLite (компенсирует ограничения ALTER TABLE) |
| aiosqlite | latest | Async-драйвер SQLite | Оборачивает SQLite в async-интерфейс через фоновый поток. Не настоящий async I/O, но для локального приложения с одним пользователем это не проблема |

**Важно про SQLite + Alembic:** SQLite не поддерживает большинство ALTER TABLE операций. Alembic решает это через batch migrations (`op.batch_alter_table()`). Это нужно настроить с самого начала, иначе первая же миграция с изменением колонки сломается.

#### Валидация и конфигурация

| Библиотека | Версия | Назначение | Почему |
|------------|--------|------------|--------|
| Pydantic | 2.12.x | Валидация данных / Схемы API | Встроен в FastAPI. Pydantic v2 значительно быстрее v1 (Rust-ядро). Используется для request/response моделей |
| pydantic-settings | latest | Управление настройками | Загрузка конфигурации из .env файлов и переменных окружения. Хранит GEMINI_API_KEY и другие настройки |

**Почему не SQLModel:** SQLModel (от автора FastAPI) объединяет SQLAlchemy и Pydantic модели в одну. Звучит удобно, но на практике смешение слоев БД и API создает проблемы при росте проекта. Лучше держать SQLAlchemy-модели и Pydantic-схемы раздельно.

---

### AI: Google Gemini API

| Технология | Версия | Назначение | Почему |
|------------|--------|------------|--------|
| google-genai | 1.66.x | Python SDK для Gemini | **Новый** официальный SDK (заменяет устаревший `google-generativeai`). Поддерживает и AI Studio, и Vertex AI. GA с мая 2025 |

**Уверенность:** ВЫСОКАЯ -- версия 1.66.0 подтверждена на PyPI (релиз 4 марта 2026).

#### Рекомендуемые модели

| Модель | ID | Использование | Стоимость |
|--------|-----|---------------|-----------|
| Gemini 2.5 Flash | `gemini-2.5-flash` | **Основная модель.** Генерация задач, парсинг заметок, приоритизация | Низкая -- оптимизирована для скорости и стоимости |
| Gemini 2.5 Flash-Lite | `gemini-2.5-flash-lite` | Классификация заметок, извлечение проектов из текста | Минимальная -- для высокочастотных простых запросов |
| Gemini 2.5 Pro | `gemini-2.5-pro` | Резерв для сложного анализа (если Flash не справится с контекстом нескольких проектов) | Высокая -- использовать только при необходимости |

**Рекомендация:** Начать с `gemini-2.5-flash` для всех задач. Переключаться на Pro только если качество генерации недостаточно для сложных мультипроектных контекстов.

**КРИТИЧНО: `google-generativeai` (старый SDK) устарел!** Поддержка прекращена 30 ноября 2025. Использовать только `google-genai` (новый SDK). Импорт: `from google import genai`, а не `import google.generativeai`.

---

### Инфраструктура разработки

| Инструмент | Версия | Назначение | Почему |
|------------|--------|------------|--------|
| Node.js | 22 LTS | Runtime для Next.js | LTS-версия, стабильна для продакшена |
| pnpm | 9.x | Пакетный менеджер (JS) | Быстрее npm, экономит место на диске. Next.js 16 нативно поддерживает |
| uv | latest | Пакетный менеджер (Python) | Замена pip + venv. В 10-100x быстрее pip, управляет виртуальным окружением |
| ESLint | 9.x | Линтинг JS/TS | Встроен в Next.js 16, flat config |
| Ruff | latest | Линтинг/форматирование Python | Замена flake8 + black + isort. Один инструмент, написан на Rust, мгновенный |
| pytest | 8.x | Тестирование Python | Стандарт для Python-тестов |
| pytest-asyncio | latest | Async-тесты | Для тестирования async-эндпоинтов FastAPI |

---

## Чего НЕ использовать

| Категория | Не использовать | Почему |
|-----------|----------------|--------|
| AI SDK | `google-generativeai` | Устарел (EOL: 30.11.2025). Только `google-genai` |
| ORM | SQLModel | Смешивает слои БД и API. Проблемы при росте |
| ORM | Tortoise ORM | Менее зрелый, меньше сообщество, нет batch migrations для SQLite |
| CSS | CSS Modules | Tailwind v4 покрывает все потребности, CSS Modules добавляет лишнюю сложность |
| State | Redux / Redux Toolkit | Избыточен для локального приложения одного пользователя. 15KB vs 1KB (Zustand) |
| State | React Context (для глобального состояния) | Вызывает ненужные ре-рендеры. Хорош только для простого проброса значений (тема, локаль) |
| Fetch | axios | Встроенный fetch + TanStack Query полностью покрывают потребности |
| Даты | moment.js | Устарел, огромный bundle. date-fns -- современная замена |
| DB | PostgreSQL / MySQL | Избыточны для одного пользователя. Требуют установки и настройки сервера |

---

## Установка

### Frontend

```bash
# Создание проекта
pnpm create next-app@latest daypilot-frontend --typescript --tailwind --eslint --app --use-pnpm

# Дополнительные зависимости
pnpm add zustand @tanstack/react-query date-fns

# shadcn/ui (инициализация)
pnpm dlx shadcn@latest init
pnpm dlx shadcn@latest add button card checkbox input textarea dialog tabs
```

### Backend

```bash
# Инициализация проекта
uv init daypilot-backend
cd daypilot-backend

# Основные зависимости
uv add "fastapi[standard]" "sqlalchemy[asyncio]" aiosqlite alembic pydantic-settings google-genai

# Dev-зависимости
uv add --dev pytest pytest-asyncio httpx ruff
```

### Переменные окружения (.env)

```bash
# Backend
GEMINI_API_KEY=your-api-key-here
DATABASE_URL=sqlite+aiosqlite:///./daypilot.db
```

---

## Структура проекта (рекомендуемая)

### Frontend

```
daypilot-frontend/
  src/
    app/                  # Next.js App Router
      layout.tsx          # Корневой layout
      page.tsx            # Главная страница (сегодняшние задачи)
      notes/
        page.tsx          # Страница загрузки заметок
      history/
        page.tsx          # История задач
    components/
      ui/                 # shadcn/ui компоненты
      tasks/              # Компоненты задач
      notes/              # Компоненты заметок
    lib/
      api.ts              # Клиент для FastAPI
      store.ts            # Zustand store
      utils.ts            # Утилиты
    types/
      index.ts            # TypeScript типы
```

### Backend

```
daypilot-backend/
  app/
    main.py               # FastAPI приложение, CORS
    config.py             # Pydantic Settings
    database.py           # SQLAlchemy async engine, session
    models/               # SQLAlchemy модели
      note.py
      task.py
      project.py
      mood.py
    schemas/              # Pydantic схемы (request/response)
      note.py
      task.py
    routers/              # API endpoints
      notes.py
      tasks.py
      projects.py
    services/             # Бизнес-логика
      ai_service.py       # Взаимодействие с Gemini
      task_generator.py   # Генерация задач из заметок
      note_parser.py      # Парсинг свободного текста
  alembic/                # Миграции
  tests/
  .env
  pyproject.toml
```

---

## Взаимодействие Frontend-Backend

**Протокол:** REST API через HTTP. Frontend (Next.js) делает запросы к Backend (FastAPI) через TanStack Query.

**CORS:** FastAPI должен разрешить запросы с `localhost:3000` (порт Next.js dev-сервера). Настраивается через `CORSMiddleware`.

**Типизация:** FastAPI автогенерирует OpenAPI-схему (`/docs`). Можно сгенерировать TypeScript-типы из OpenAPI через `openapi-typescript` для синхронизации типов между frontend и backend.

**Порты по умолчанию:**
- Frontend: `http://localhost:3000`
- Backend: `http://localhost:8000`

---

## Источники

- [Next.js 16.1 Blog](https://nextjs.org/blog/next-16-1) -- ВЫСОКАЯ уверенность
- [Next.js 16 Blog](https://nextjs.org/blog/next-16) -- ВЫСОКАЯ уверенность
- [FastAPI PyPI](https://pypi.org/project/fastapi/) -- ВЫСОКАЯ уверенность
- [Tailwind CSS v4.0 Release](https://tailwindcss.com/blog/tailwindcss-v4) -- ВЫСОКАЯ уверенность
- [google-genai PyPI](https://pypi.org/project/google-genai/) -- ВЫСОКАЯ уверенность
- [Google GenAI SDK GitHub](https://github.com/googleapis/python-genai) -- ВЫСОКАЯ уверенность
- [Gemini API Models](https://ai.google.dev/gemini-api/docs/models) -- ВЫСОКАЯ уверенность
- [SQLAlchemy 2.0 Async Docs](https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html) -- ВЫСОКАЯ уверенность
- [Alembic Batch Migrations](https://alembic.sqlalchemy.org/en/latest/batch.html) -- ВЫСОКАЯ уверенность
- [Pydantic PyPI](https://pypi.org/project/pydantic/) -- ВЫСОКАЯ уверенность
- [shadcn/ui Next.js Installation](https://ui.shadcn.com/docs/installation/next) -- ВЫСОКАЯ уверенность
- [TanStack Query](https://tanstack.com/query/latest) -- ВЫСОКАЯ уверенность
