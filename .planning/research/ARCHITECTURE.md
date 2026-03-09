# Архитектура системы

**Проект:** DayPilot -- AI-планировщик дня
**Исследовано:** 2026-03-09
**Достоверность:** MEDIUM-HIGH (паттерны подтверждены официальной документацией и реальными проектами)

## Рекомендуемая архитектура

Два отдельных процесса -- Next.js (фронтенд) и FastAPI (бэкенд) -- работающие локально и общающиеся через REST API. Next.js выступает в роли чистого UI-клиента, вся бизнес-логика и AI-интеграция живут на стороне FastAPI.

```
+-----------------------+         HTTP/REST         +---------------------------+
|                       |  <--------------------->  |                           |
|   Next.js Frontend    |       localhost:3000      |   FastAPI Backend         |
|   (TypeScript/React)  |       -> :8000            |   (Python)                |
|                       |                           |                           |
|  - UI компоненты      |                           |  - REST API эндпоинты     |
|  - Состояние (React)  |                           |  - Бизнес-логика          |
|  - Формы ввода        |                           |  - AI-сервис (Gemini)     |
|  - Отображение задач  |                           |  - Хранилище (SQLite)     |
|                       |                           |                           |
+-----------------------+                           +---------------------------+
                                                              |
                                                              | google-genai SDK
                                                              v
                                                    +-------------------+
                                                    | Google Gemini API |
                                                    +-------------------+
```

### Почему два процесса, а не монолит

1. **Python SDK для Gemini** -- `google-genai` -- нативная библиотека, проще и надежнее чем вызов из Node.js
2. **Разделение ответственности** -- фронтенд отвечает за UX, бэкенд за данные и AI
3. **Независимая отладка** -- можно тестировать бэкенд через Swagger UI (FastAPI генерирует автоматически)
4. **Стандартный паттерн** -- подтверждается шаблонами вроде [nextjs-fastapi-template](https://github.com/vintasoftware/nextjs-fastapi-template)

## Компоненты и границы

### Frontend (Next.js + TypeScript + Tailwind)

| Компонент | Ответственность | Взаимодействует с |
|-----------|----------------|-------------------|
| **Страница "Утренний сеанс"** | Форма ввода настроения + выбор проектов + заметки | API бэкенда (POST /sessions) |
| **Страница "Задачи на сегодня"** | Список задач с чекбоксами, приоритеты | API бэкенда (GET/PATCH /tasks) |
| **Страница "Заметки"** | Загрузка/вставка заметок, просмотр истории | API бэкенда (POST /notes, GET /notes) |
| **Страница "Аналитика"** | Графики продуктивности, история | API бэкенда (GET /analytics) |
| **Компоненты UI** | Кнопки, карточки, модалки, layout | Внутренние, без внешних вызовов |
| **HTTP-клиент** | Обертка над fetch/axios для вызовов к бэкенду | FastAPI API |

**Ключевое решение:** Использовать Next.js App Router, но **без** Server Components для вызовов к бэкенду. Все вызовы -- клиентские (из браузера напрямую к FastAPI на localhost:8000). Причина: для локального приложения BFF-слой избыточен, добавляет сложность без пользы.

### Backend (FastAPI + Python)

| Компонент | Ответственность | Взаимодействует с |
|-----------|----------------|-------------------|
| **Роутеры (routes/)** | HTTP-эндпоинты, валидация запросов через Pydantic | Сервисы |
| **Сервисы (services/)** | Бизнес-логика: создание сеанса, генерация задач, аналитика | Репозитории, AI-сервис |
| **AI-сервис (services/ai.py)** | Промпт-инженерия, вызов Gemini API, парсинг ответов | Google Gemini API |
| **Репозитории (repositories/)** | CRUD-операции с базой данных | SQLite через SQLAlchemy |
| **Модели (models/)** | SQLAlchemy ORM-модели (таблицы) | Используются репозиториями |
| **Схемы (schemas/)** | Pydantic-модели для запросов/ответов API | Используются роутерами и сервисами |
| **Конфигурация (core/)** | Настройки приложения, API-ключ Gemini | Используется всеми модулями |
| **База данных (db/)** | Подключение к SQLite, сессии, миграции | Используется репозиториями |

### Структура директорий бэкенда

```
backend/
  app/
    main.py                # FastAPI application, CORS, подключение роутеров
    core/
      config.py            # Pydantic Settings (GEMINI_API_KEY, DB_URL)
    db/
      database.py          # SQLAlchemy engine, SessionLocal
      migrations/           # Alembic (опционально для v1)
    models/
      note.py              # Заметка (id, project_id, content, created_at)
      project.py           # Проект (id, name, description, is_active)
      task.py              # Задача (id, session_id, title, priority, is_done, ...)
      session.py           # Сеанс планирования (id, date, mood, selected_projects)
      mood_log.py          # Лог настроения (id, session_id, mood_text, created_at)
    schemas/
      note.py              # NoteCreate, NoteResponse
      task.py              # TaskCreate, TaskResponse, TaskUpdate
      session.py           # SessionCreate, SessionResponse
    repositories/
      note_repo.py
      task_repo.py
      session_repo.py
      project_repo.py
    services/
      planning_service.py  # Оркестрация: собрать контекст -> вызвать AI -> сохранить задачи
      ai_service.py        # Формирование промпта, вызов Gemini, парсинг структурированного ответа
      note_service.py      # Парсинг заметок, извлечение проектов
      analytics_service.py # Подсчет статистики продуктивности
    routes/
      sessions.py          # POST /sessions (утренний сеанс)
      tasks.py             # GET/PATCH /tasks
      notes.py             # POST/GET /notes
      projects.py          # GET/POST/PATCH /projects
      analytics.py         # GET /analytics
  requirements.txt
  .env                     # GEMINI_API_KEY
```

### Структура директорий фронтенда

```
frontend/
  src/
    app/
      page.tsx             # Главная -> редирект на /session или /tasks
      session/
        page.tsx           # Утренний сеанс
      tasks/
        page.tsx           # Задачи на сегодня
      notes/
        page.tsx           # Управление заметками
      analytics/
        page.tsx           # Аналитика
      layout.tsx           # Общий layout с навигацией
    components/
      ui/                  # Переиспользуемые UI-компоненты
      TaskCard.tsx
      NoteEditor.tsx
      MoodSelector.tsx
      ProjectSelector.tsx
    lib/
      api.ts               # HTTP-клиент (обертка над fetch к localhost:8000)
      types.ts             # TypeScript-типы, дублирующие Pydantic-схемы
    hooks/
      useTasks.ts          # React Query / SWR хуки для данных
      useSession.ts
```

## Поток данных

### Основной сценарий: Утренний сеанс планирования

```
1. Пользователь открывает /session
2. Вводит настроение (текст) и выбирает проекты для работы сегодня
3. Frontend -> POST /api/sessions { mood, project_ids, free_text_notes }
4. Backend (planning_service):
   a. Сохраняет лог настроения в mood_log
   b. Загружает из БД:
      - Активные проекты с описаниями
      - Последние заметки по выбранным проектам
      - Невыполненные задачи за прошлые дни
      - Историю выполненных задач (последние 7 дней)
   c. Формирует промпт для Gemini с полным контекстом
   d. Вызывает Gemini API через ai_service
   e. Парсит структурированный ответ (JSON) в список задач
   f. Сохраняет задачи в БД с привязкой к сеансу
   g. Возвращает список задач клиенту
5. Frontend отображает задачи с приоритетами
```

### Поток: Отметка задачи выполненной

```
1. Пользователь кликает чекбокс на задаче
2. Frontend -> PATCH /api/tasks/{id} { is_done: true, completed_at: now }
3. Backend обновляет запись в SQLite
4. Frontend обновляет UI (оптимистичное обновление)
```

### Поток: Загрузка заметок

```
1. Пользователь вставляет текст или загружает .md/.txt файл
2. Frontend -> POST /api/notes { content, project_id? }
3. Backend (note_service):
   a. Если project_id не указан -- пытается определить проект из контекста (опционально через AI)
   b. Сохраняет заметку в БД
   c. Возвращает подтверждение
```

### Поток: Перенос невыполненных задач

```
1. При создании нового сеанса (утро следующего дня)
2. planning_service автоматически:
   a. Находит невыполненные задачи за вчера
   b. Включает их в контекст промпта для Gemini
   c. AI решает: перенести как есть, переформулировать, или отбросить
   d. Результат -- в новом списке задач на сегодня
```

## Модель данных (SQLite)

```sql
-- Проекты пользователя
CREATE TABLE projects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Заметки по проектам
CREATE TABLE notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER REFERENCES projects(id),
    content TEXT NOT NULL,
    source TEXT DEFAULT 'paste',  -- 'paste' | 'file'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Сеансы планирования (один в день)
CREATE TABLE sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date DATE NOT NULL UNIQUE,
    mood_text TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Связь сеанс <-> выбранные проекты
CREATE TABLE session_projects (
    session_id INTEGER REFERENCES sessions(id),
    project_id INTEGER REFERENCES projects(id),
    PRIMARY KEY (session_id, project_id)
);

-- Задачи, сгенерированные AI
CREATE TABLE tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id INTEGER REFERENCES sessions(id),
    project_id INTEGER REFERENCES projects(id),
    title TEXT NOT NULL,
    description TEXT,
    priority INTEGER DEFAULT 2,  -- 1=высокий, 2=средний, 3=низкий
    is_done BOOLEAN DEFAULT FALSE,
    carried_over_from INTEGER REFERENCES tasks(id),  -- если перенесена
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP
);
```

## Паттерны для реализации

### Паттерн 1: Структурированный вывод от Gemini

**Что:** Просить Gemini возвращать JSON вместо свободного текста.
**Зачем:** Надежный парсинг ответов без хрупких регулярных выражений.
**Как:**

```python
# ai_service.py
import google.genai as genai

async def generate_tasks(context: PlanningContext) -> list[TaskSuggestion]:
    prompt = build_planning_prompt(context)

    client = genai.Client(api_key=settings.GEMINI_API_KEY)
    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=prompt,
        config=genai.types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=TaskListSchema,  # Pydantic-модель
        ),
    )

    tasks = parse_tasks(response.text)
    return tasks
```

**Достоверность:** MEDIUM -- паттерн из документации Gemini API, но конкретная реализация `response_schema` требует проверки актуальной версии SDK.

### Паттерн 2: Контекстное окно как "память"

**Что:** Вместо сложных систем RAG -- просто собирать релевантный контекст из SQLite и передавать в промпт.
**Зачем:** Для 4-6 проектов и недельных заметок контекст легко помещается в окно Gemini (1M+ токенов).
**Как:**

```python
# planning_service.py
async def create_daily_plan(session: SessionCreate, db: AsyncSession):
    # Собираем контекст из БД
    context = PlanningContext(
        projects=await project_repo.get_active(db),
        recent_notes=await note_repo.get_recent(db, days=7),
        pending_tasks=await task_repo.get_undone(db),
        completed_tasks=await task_repo.get_completed_recent(db, days=7),
        mood=session.mood_text,
        selected_projects=session.project_ids,
    )

    # Отправляем все в Gemini
    tasks = await ai_service.generate_tasks(context)

    # Сохраняем результат
    saved = await task_repo.bulk_create(db, tasks, session_id=session.id)
    return saved
```

**Достоверность:** HIGH -- стандартный подход для небольших приложений, подтвержден многими источниками.

### Паттерн 3: CORS для локальной связи фронт-бэк

**Что:** Настроить CORS на FastAPI для разрешения запросов с localhost:3000.
**Как:**

```python
# main.py
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**Достоверность:** HIGH -- стандартный паттерн из документации FastAPI.

### Паттерн 4: Оптимистичные обновления на фронте

**Что:** При отметке задачи -- сначала обновить UI, потом отправить запрос на бэкенд.
**Зачем:** Мгновенный отклик для пользователя, задержки сети незаметны.
**Достоверность:** HIGH -- стандартный UX-паттерн.

## Анти-паттерны

### Анти-паттерн 1: BFF-слой через Next.js API Routes

**Что:** Проксировать все вызовы к FastAPI через Next.js Route Handlers.
**Почему плохо:** Для локального приложения с одним пользователем это лишний слой, удваивающий latency и количество кода. BFF полезен для авторизации и кеширования в продакшене, но здесь нет ни того, ни другого.
**Вместо этого:** Прямые вызовы с клиента на FastAPI.

### Анти-паттерн 2: Хранение всей истории в контексте AI

**Что:** Отправлять ВСЮ историю заметок и задач в каждый промпт.
**Почему плохо:** Рост стоимости токенов, замедление ответов, деградация качества при большом контексте.
**Вместо этого:** Отбирать только релевантный контекст: последние 7 дней заметок, невыполненные задачи, краткие описания проектов.

### Анти-паттерн 3: Свободный текст от AI вместо JSON

**Что:** Просить AI отвечать текстом и парсить регулярными выражениями.
**Почему плохо:** Хрупкий парсинг, ломается при любом изменении формата ответа.
**Вместо этого:** Использовать structured output (JSON schema) в Gemini API.

### Анти-паттерн 4: Синхронные вызовы к Gemini

**Что:** Блокирующие вызовы к API в синхронном коде.
**Почему плохо:** FastAPI -- асинхронный фреймворк. Синхронный вызов блокирует event loop.
**Вместо этого:** Использовать `async`/`await` для всех I/O операций.

## Рекомендуемый порядок сборки

Порядок основан на зависимостях между компонентами.

```
Фаза 1: Фундамент
  [SQLite + модели] -> [Репозитории] -> [Базовые роутеры CRUD]
  [Next.js scaffold] -> [Layout + навигация]

Фаза 2: Ядро AI
  [AI-сервис (Gemini)] -> [Planning-сервис] -> [Роутер сеансов]
  [Утренний сеанс UI] -> [Интеграция с бэкендом]

Фаза 3: Управление задачами
  [Список задач UI] -> [Чекбоксы, приоритеты] -> [Перенос задач]

Фаза 4: Заметки и контекст
  [Загрузка заметок] -> [Привязка к проектам] -> [Контекст в AI-промпте]

Фаза 5: Аналитика и полировка
  [Аналитика продуктивности] -> [История] -> [UI-полировка]
```

**Обоснование порядка:**
- БД и модели -- фундамент для всего остального, строятся первыми
- AI-сервис -- ключевая ценность продукта, интегрируется сразу после фундамента
- Задачи -- основной рабочий экран пользователя, третий приоритет
- Заметки обогащают контекст для AI, но продукт работает и без них (через прямой ввод в сеансе)
- Аналитика -- приятное дополнение, не блокирует основной сценарий

## Масштабирование (в контексте проекта)

Проект -- локальный, для одного пользователя. Масштабирование в классическом смысле не требуется. Но есть рост данных:

| Аспект | 1 месяц | 6 месяцев | 2 года |
|--------|---------|-----------|--------|
| Заметки | ~30 записей | ~180 записей | ~700 записей |
| Задачи | ~150 записей | ~900 записей | ~3600 записей |
| Размер SQLite | < 1 МБ | < 5 МБ | < 20 МБ |
| Контекст для AI | Все вмещается | Нужна фильтрация по дате | Нужна суммаризация старых данных |

SQLite справится с таким объемом без проблем. Единственный вопрос роста -- стоимость токенов при увеличении контекста, решается фильтрацией по дате и суммаризацией.

## Источники

- [Next.js FastAPI Template (Vinta Software)](https://github.com/vintasoftware/nextjs-fastapi-template) -- референсный шаблон архитектуры
- [FastAPI Best Practices](https://github.com/zhanymkanov/fastapi-best-practices) -- структура проекта, разделение слоев
- [FastAPI: SQL Databases](https://fastapi.tiangolo.com/tutorial/sql-databases/) -- официальная документация по работе с БД
- [Next.js Backend for Frontend](https://nextjs.org/docs/app/guides/backend-for-frontend) -- официальная документация BFF-паттерна
- [Gemini API Quickstart](https://ai.google.dev/gemini-api/docs/quickstart) -- официальная документация Gemini
- [Full-Stack AI Agent Template (FastAPI + Next.js)](https://github.com/vstorm-co/full-stack-fastapi-nextjs-llm-template) -- референс AI-приложения
- [Structuring a FastAPI Project](https://dev.to/mohammad222pr/structuring-a-fastapi-project-best-practices-53l6) -- сравнение подходов к структуре
