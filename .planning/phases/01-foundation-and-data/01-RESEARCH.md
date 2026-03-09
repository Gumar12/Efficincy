# Phase 1: Фундамент и данные - Research

**Researched:** 2026-03-09
**Domain:** Full-stack monorepo: Next.js (фронтенд) + FastAPI (бэкенд) + SQLite (БД)
**Confidence:** HIGH

## Summary

Фаза 1 создаёт рабочий скелет приложения DayPilot: монорепо с Next.js фронтендом и FastAPI бэкендом, данные в SQLite. Пользователь должен мочь создавать проекты, вводить заметки свободным текстом, выбирать проекты "на сегодня". Все данные сохраняются между перезапусками.

Стек полностью определён пользователем: Next.js + TypeScript + Tailwind CSS (фронтенд), Python + FastAPI + SQLite (бэкенд). На текущий момент (март 2026) актуальны Next.js 15.x (стабильная ветка; Next.js 16 вышел, но для нового проекта без сложных требований SSR/middleware 15.x — надёжный выбор), FastAPI с Pydantic v2, Tailwind CSS v4, SQLAlchemy 2.x async с aiosqlite.

**Primary recommendation:** Использовать Next.js 15.x + Tailwind CSS v4 + shadcn/ui (фронт), FastAPI + SQLAlchemy 2.x + aiosqlite + Alembic (бэк), concurrently для параллельного запуска. Sonner для тостов.

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
- Табы сверху для переключения разделов (Проекты, Заметки) — в фазе 1 только два таба
- Мини-хедер: название приложения слева, табы по центру
- Минимализм: чистый интерфейс, много воздуха, нейтральные цвета (как Linear, Things 3)
- Светлая тема, русский язык интерфейса
- Центрированный контент с max-width
- Простой textarea для заметок (не rich text, не markdown-редактор)
- Авторастяжение поля при наборе (как Slack/Telegram)
- Выпадающий список проектов над textarea для привязки заметки
- Явное сохранение кнопкой «Сохранить» или Ctrl+Enter
- Поле очищается после сохранения
- Placeholder с примером формата
- Список заметок под полем ввода (новые сверху, с датой и проектом)
- Редактирование и удаление существующих заметок
- Карточки проектов в сетке (2-3 в ряд)
- Карточка: название, описание, кол-во заметок, цветовая полоска, дата последней заметки
- Создание через модалку (кнопка «+ Новый»)
- Поля: название (обязательно), описание и цвет (опционально)
- Редактирование и удаление проектов (удаление с подтверждением)
- Без статусов — выбор «на сегодня» через клик на карточку (подсветка рамкой/фоном)
- Выбор сбрасывается каждый календарный день
- Empty state: текст + кнопка создания
- Стартовая страница — страница проектов
- Два пути к заметкам: таб «Заметки» и клик на карточку проекта
- Monorepo: frontend/ и backend/ в корне
- Корневой package.json со скриптами запуска
- Одна команда запускает фронт и бэк (concurrently)
- SQLite файл в backend/data/ (.gitignore)
- Новый день в 00:00, сессия = визит, заметка привязана к проекту и сессии
- Тосты для уведомлений (зелёные — успех, красные — ошибки)

### Claude's Discretion
- Точные отступы, типографика и анимации
- Выбор библиотеки тостов
- Структура компонентов и API-эндпоинтов
- Конкретная реализация concurrently-запуска
- Схема таблиц SQLite (с учётом решений выше)
- Error boundary и loading states
- Точный дизайн модалки создания проекта

### Deferred Ideas (OUT OF SCOPE)
None — обсуждение осталось в рамках фазы
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|-----------------|
| INPUT-01 | Пользователь может вставить заметки свободным текстом | Textarea с авторастяжением, API POST /api/notes, SQLAlchemy модель Note |
| INPUT-02 | Пользователь может указать проект для заметки | Выпадающий список проектов, FK note->project в БД, API с project_id |
| PROJ-01 | Пользователь может создавать проекты | Модалка создания, API POST /api/projects, модель Project |
| PROJ-02 | Пользователь может просматривать список проектов | Карточки в сетке, API GET /api/projects с аггрегацией заметок |
| PROJ-03 | Пользователь может выбирать проекты на сегодня | Клик-подсветка, API POST /api/projects/{id}/select-today, модель DailySelection |
| MEM-01 | Система хранит историю заметок и задач в SQLite | SQLite + WAL mode, SQLAlchemy async, Alembic миграции |
</phase_requirements>

## Standard Stack

### Core

| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| Next.js | 15.x (latest 15.5+) | Фронтенд-фреймворк (App Router) | Стабильная ветка, все фичи App Router доступны. Next.js 16 вышел, но 15.x — проверенный выбор |
| React | 19.x | UI библиотека | Бандлится с Next.js 15 |
| TypeScript | 5.x | Типизация | Стандарт для Next.js проектов |
| Tailwind CSS | 4.x | Стилизация | CSS-first конфигурация, v4 — текущий стандарт |
| FastAPI | latest (0.115+) | REST API бэкенд | Выбор пользователя, Pydantic v2 нативно |
| SQLAlchemy | 2.x | ORM / database toolkit | Стандарт для Python, полная async поддержка |
| aiosqlite | 0.20+ | Async SQLite driver | Единственный async драйвер SQLite для SQLAlchemy |
| Pydantic | 2.7+ | Валидация данных | Встроен в FastAPI, Rust-ядро для производительности |
| Alembic | 1.13+ | Миграции БД | Стандарт миграций для SQLAlchemy |
| uvicorn | 0.30+ | ASGI сервер | Стандарт для FastAPI |

### Supporting

| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| sonner | 1.x | Toast-уведомления | Для всех уведомлений (успех/ошибка) |
| shadcn/ui | latest | UI компоненты | Dialog, Button, Select, Card — не устанавливается как пакет, копируется через CLI |
| concurrently | 9.x | Параллельный запуск | Запуск фронта и бэка одной командой |
| lucide-react | latest | Иконки | Стандартные иконки для shadcn/ui |

### Alternatives Considered

| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| sonner | react-hot-toast | Sonner легче (2-3KB), лучше интеграция с shadcn/ui, автоматическая темизация |
| shadcn/ui | Radix UI напрямую | shadcn/ui даёт готовые стилизованные компоненты поверх Radix, меньше работы |
| SQLAlchemy | SQLModel | SQLModel — обёртка над SQLAlchemy от автора FastAPI, но менее гибкая, хуже документация для сложных случаев |
| Alembic | Ручные SQL-скрипты | Alembic отслеживает изменения моделей автоматически, не нужно писать миграции вручную |
| Next.js 15 | Next.js 16 | Next.js 16 вводит breaking changes (async request APIs, proxy вместо middleware). Для простого SPA без SSR-зависимостей 15.x проще и стабильнее |

**Installation (frontend/):**
```bash
npx create-next-app@latest frontend --typescript --tailwind --app --src-dir --use-pnpm
cd frontend
npx shadcn@latest init
npx shadcn@latest add button card dialog input select textarea
pnpm add sonner lucide-react
```

**Installation (backend/):**
```bash
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# .venv\Scripts\activate   # Windows
pip install fastapi uvicorn sqlalchemy aiosqlite alembic pydantic-settings
```

**Installation (root):**
```bash
npm init -y
npm install concurrently --save-dev
```

## Architecture Patterns

### Recommended Project Structure
```
daypilot/
├── package.json              # Корневой: scripts для запуска
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── layout.tsx        # Root layout с Toaster
│   │   │   ├── page.tsx          # Redirect to /projects
│   │   │   ├── projects/
│   │   │   │   └── page.tsx      # Страница проектов
│   │   │   └── notes/
│   │   │       └── page.tsx      # Страница заметок (все/по проекту)
│   │   ├── components/
│   │   │   ├── ui/               # shadcn/ui компоненты
│   │   │   ├── layout/
│   │   │   │   └── header.tsx    # Хедер с табами
│   │   │   ├── projects/
│   │   │   │   ├── project-card.tsx
│   │   │   │   ├── project-grid.tsx
│   │   │   │   ├── project-dialog.tsx
│   │   │   │   └── empty-state.tsx
│   │   │   └── notes/
│   │   │       ├── note-input.tsx
│   │   │       ├── note-list.tsx
│   │   │       └── note-item.tsx
│   │   ├── lib/
│   │   │   ├── api.ts            # API клиент (fetch обёртка)
│   │   │   └── utils.ts          # shadcn/ui cn() и утилиты
│   │   └── types/
│   │       └── index.ts          # TypeScript типы
│   ├── next.config.ts
│   ├── tailwind.config.ts
│   └── package.json
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py               # FastAPI app, CORS, роутеры
│   │   ├── database.py           # Async engine, session factory
│   │   ├── models.py             # SQLAlchemy модели
│   │   ├── schemas.py            # Pydantic схемы
│   │   └── routers/
│   │       ├── __init__.py
│   │       ├── projects.py       # CRUD проектов
│   │       ├── notes.py          # CRUD заметок
│   │       └── sessions.py       # Управление сессиями
│   ├── alembic/
│   │   ├── env.py
│   │   └── versions/
│   ├── alembic.ini
│   ├── data/                     # SQLite файл (в .gitignore)
│   │   └── .gitkeep
│   ├── requirements.txt
│   └── .venv/                    # Виртуальное окружение
└── .gitignore
```

### Pattern 1: API Proxy через Next.js Rewrites
**What:** Фронтенд проксирует /api/* запросы на FastAPI бэкенд
**When to use:** Всегда в dev-режиме, чтобы избежать CORS проблем
**Example:**
```typescript
// frontend/next.config.ts
import type { NextConfig } from 'next';

const nextConfig: NextConfig = {
  async rewrites() {
    return [
      {
        source: '/api/:path*',
        destination: 'http://127.0.0.1:8000/api/:path*',
      },
    ];
  },
};

export default nextConfig;
```

### Pattern 2: Async Database Session (FastAPI + SQLAlchemy)
**What:** Асинхронное подключение к SQLite с WAL mode
**When to use:** Все операции с БД
**Example:**
```python
# backend/app/database.py
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import event
import sqlite3

DATABASE_URL = "sqlite+aiosqlite:///./data/daypilot.db"

engine = create_async_engine(DATABASE_URL, echo=False)

# WAL mode через sync listener на уровне DBAPI
@event.listens_for(engine.sync_engine, "connect")
def set_sqlite_pragma(dbapi_conn, connection_record):
    if isinstance(dbapi_conn, sqlite3.Connection):
        cursor = dbapi_conn.cursor()
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.execute("PRAGMA busy_timeout=5000")
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

class Base(DeclarativeBase):
    pass

async def get_db():
    async with async_session() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
```

### Pattern 3: FastAPI Router + Pydantic Schema
**What:** Структурированные роутеры с валидацией через Pydantic v2
**When to use:** Все API эндпоинты
**Example:**
```python
# backend/app/schemas.py
from pydantic import BaseModel, ConfigDict
from datetime import datetime

class ProjectCreate(BaseModel):
    name: str
    description: str | None = None
    color: str | None = None

class ProjectResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None
    color: str | None
    created_at: datetime
    notes_count: int = 0
    last_note_at: datetime | None = None

# backend/app/routers/projects.py
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app import schemas

router = APIRouter(prefix="/api/projects", tags=["projects"])

@router.get("/", response_model=list[schemas.ProjectResponse])
async def list_projects(db: AsyncSession = Depends(get_db)):
    # ... query logic
    pass

@router.post("/", response_model=schemas.ProjectResponse, status_code=201)
async def create_project(
    project: schemas.ProjectCreate,
    db: AsyncSession = Depends(get_db)
):
    # ... creation logic
    pass
```

### Pattern 4: API Client на фронтенде
**What:** Типизированная обёртка над fetch для вызова бэкенда
**When to use:** Все вызовы API из React компонентов
**Example:**
```typescript
// frontend/src/lib/api.ts
const API_BASE = '/api';

async function request<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${url}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: 'Ошибка сервера' }));
    throw new Error(error.detail || `HTTP ${res.status}`);
  }
  return res.json();
}

export const api = {
  projects: {
    list: () => request<Project[]>('/projects/'),
    create: (data: ProjectCreate) =>
      request<Project>('/projects/', { method: 'POST', body: JSON.stringify(data) }),
    update: (id: number, data: Partial<ProjectCreate>) =>
      request<Project>(`/projects/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
    delete: (id: number) =>
      request<void>(`/projects/${id}`, { method: 'DELETE' }),
    selectToday: (id: number) =>
      request<void>(`/projects/${id}/select-today`, { method: 'POST' }),
  },
  notes: {
    list: (projectId?: number) =>
      request<Note[]>(`/notes/${projectId ? `?project_id=${projectId}` : ''}`),
    create: (data: NoteCreate) =>
      request<Note>('/notes/', { method: 'POST', body: JSON.stringify(data) }),
    update: (id: number, data: { content: string }) =>
      request<Note>(`/notes/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
    delete: (id: number) =>
      request<void>(`/notes/${id}`, { method: 'DELETE' }),
  },
};
```

### Pattern 5: Concurrently-запуск
**What:** Одна команда запускает фронт и бэк
**Example:**
```json
// package.json (корневой)
{
  "name": "daypilot",
  "private": true,
  "scripts": {
    "dev": "concurrently -n front,back -c blue,green \"npm run dev:frontend\" \"npm run dev:backend\"",
    "dev:frontend": "cd frontend && npm run dev",
    "dev:backend": "cd backend && .venv/Scripts/python -m uvicorn app.main:app --reload --port 8000"
  },
  "devDependencies": {
    "concurrently": "^9.0.0"
  }
}
```

### Anti-Patterns to Avoid
- **CORS вместо proxy:** Не добавляйте CORS wildcard на бэкенд в продакшне. Используйте Next.js rewrites для проксирования в dev, CORS — только как fallback
- **Синхронный SQLite в async FastAPI:** Всегда используйте aiosqlite + async_sessionmaker, иначе блокируете event loop
- **Глобальные сессии БД:** Используйте Depends(get_db) для каждого запроса, не глобальную сессию
- **Хранение состояния в React state без синхронизации с сервером:** После мутации (create/update/delete) обязательно обновляйте данные с сервера

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| UI компоненты (Dialog, Select, Card) | Свои компоненты с нуля | shadcn/ui | Accessibility, keyboard navigation, анимации — всё решено |
| Toast уведомления | Свою систему уведомлений | sonner | Очередь, автоскрытие, стили, позиционирование |
| Миграции БД | Ручные ALTER TABLE | Alembic | Версионирование, откат, autogenerate |
| Валидация данных (бэк) | Ручные проверки | Pydantic v2 | Типы, сериализация, документация автоматически |
| Авторастяжение textarea | Свой resize handler | CSS `field-sizing: content` или 5 строк JS | Браузеры с 2024 поддерживают `field-sizing: content` |

**Key insight:** Для локального single-user приложения главная ценность — скорость разработки. Каждый самописный компонент — потерянное время.

## Common Pitfalls

### Pitfall 1: SQLite файл не создаётся при первом запуске
**What goes wrong:** Приложение падает с "database not found"
**Why it happens:** Директория data/ не существует, или path неправильный
**How to avoid:** Создать startup event в FastAPI, который проверяет/создаёт директорию и запускает Alembic миграции
**Warning signs:** Ошибка при первом `npm run dev`

### Pitfall 2: Alembic с SQLite не может ALTER TABLE
**What goes wrong:** Миграция падает при добавлении/удалении колонок
**Why it happens:** SQLite не поддерживает полноценный ALTER TABLE
**How to avoid:** Использовать `render_as_batch=True` в alembic/env.py
**Warning signs:** "Cannot drop column" или "Cannot add constraint"

### Pitfall 3: CORS ошибки при fetch с фронтенда
**What goes wrong:** Браузер блокирует запросы к localhost:8000
**Why it happens:** Фронт на :3000, бэк на :8000 — разные origins
**How to avoid:** Next.js rewrites проксируют /api/* на бэкенд. Как fallback — FastAPI CORSMiddleware для dev
**Warning signs:** "CORS policy" в консоли браузера

### Pitfall 4: Tailwind v4 конфигурация отличается от v3
**What goes wrong:** Привычные утилиты не работают, конфигурация игнорируется
**Why it happens:** v4 использует CSS-first конфигурацию через @theme, не JS config
**How to avoid:** Следовать шаблону create-next-app с --tailwind, который настроит v4 автоматически. bg-gradient-to-* заменён на bg-linear-to-*
**Warning signs:** Стили не применяются, нет автокомплита

### Pitfall 5: expire_on_commit в async SQLAlchemy
**What goes wrong:** Ошибка при доступе к атрибутам модели после commit
**Why it happens:** По умолчанию SQLAlchemy "истекает" все атрибуты после commit, что требует lazy load — невозможно в async
**How to avoid:** `async_sessionmaker(expire_on_commit=False)` — уже включено в паттерне выше
**Warning signs:** "MissingGreenlet" или "Cannot access attribute after commit"

### Pitfall 6: Windows-специфичные проблемы с путями и venv
**What goes wrong:** Скрипты запуска не работают на Windows
**Why it happens:** Разные пути к Python в venv (Scripts vs bin), обратные слэши
**How to avoid:** В concurrently скриптах использовать кроссплатформенные команды. venv активация: `.venv/Scripts/python` для Windows
**Warning signs:** "python not found", "No such file" при запуске

## Code Examples

### SQLAlchemy Models
```python
# backend/app/models.py
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Date, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    color = Column(String(7), nullable=True)  # hex color, e.g. #3B82F6
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    notes = relationship("Note", back_populates="project", cascade="all, delete-orphan")
    daily_selections = relationship("DailySelection", back_populates="project", cascade="all, delete-orphan")

class Note(Base):
    __tablename__ = "notes"

    id = Column(Integer, primary_key=True, index=True)
    content = Column(Text, nullable=False)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    session_id = Column(Integer, ForeignKey("sessions.id"), nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    project = relationship("Project", back_populates="notes")
    session = relationship("Session", back_populates="notes")

class Session(Base):
    __tablename__ = "sessions"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, nullable=False)  # Календарный день
    started_at = Column(DateTime, server_default=func.now())

    notes = relationship("Note", back_populates="session")

class DailySelection(Base):
    __tablename__ = "daily_selections"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    date = Column(Date, nullable=False)  # Для какого дня выбран

    project = relationship("Project", back_populates="daily_selections")
```

### Авторастяжение Textarea
```typescript
// frontend/src/components/notes/note-input.tsx
// Простой подход: CSS field-sizing (Chrome 123+, Firefox 133+)
// Fallback: JS для старых браузеров

'use client';

import { useRef, useCallback } from 'react';

function AutoResizeTextarea({ value, onChange, ...props }: React.TextareaHTMLAttributes<HTMLTextAreaElement>) {
  const ref = useRef<HTMLTextAreaElement>(null);

  const handleChange = useCallback((e: React.ChangeEvent<HTMLTextAreaElement>) => {
    const el = e.target;
    el.style.height = 'auto';
    el.style.height = el.scrollHeight + 'px';
    onChange?.(e);
  }, [onChange]);

  return (
    <textarea
      ref={ref}
      value={value}
      onChange={handleChange}
      className="min-h-[80px] w-full resize-none overflow-hidden"
      style={{ fieldSizing: 'content' } as React.CSSProperties}
      {...props}
    />
  );
}
```

### FastAPI Startup Event
```python
# backend/app/main.py
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.routers import projects, notes, sessions
import os

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Создать директорию data/ если не существует
    os.makedirs("data", exist_ok=True)
    # Создать таблицы (в проде — через Alembic)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield

app = FastAPI(title="DayPilot API", lifespan=lifespan)

# CORS — fallback для dev, основной путь — через Next.js rewrites
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(projects.router)
app.include_router(notes.router)
app.include_router(sessions.router)
```

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Tailwind JS config | Tailwind CSS-first @theme | v4.0, Jan 2025 | Проще конфигурация, быстрее сборка |
| Pydantic v1 в FastAPI | Pydantic v2 (Rust core) | FastAPI 0.100+, 2023 | 2x быстрее валидация, новый API |
| SQLAlchemy sync | SQLAlchemy 2.x async | SA 2.0, 2023 | Полная async поддержка, нативный asyncio |
| bg-gradient-to-* | bg-linear-to-* | Tailwind v4 | Breaking change, старый синтаксис не работает |
| Next.js Pages Router | App Router | Next.js 13+, 2023 | Server Components, layouts, loading states |

**Deprecated/outdated:**
- `tailwind.config.js` для темизации (v4 использует CSS @theme)
- Pydantic v1 model syntax (`.dict()` -> `.model_dump()`, `Config` class -> `model_config`)
- `@app.on_event("startup")` в FastAPI (deprecated, используйте `lifespan`)

## Open Questions

1. **pnpm vs npm для фронтенда**
   - What we know: pnpm быстрее и экономичнее по диску
   - What's unclear: Пользователь не указал менеджер пакетов
   - Recommendation: Использовать pnpm — стандарт для Next.js проектов в 2026

2. **Нужен ли SWR/React Query для data fetching?**
   - What we know: Для простого CRUD хватит fetch + useState/useEffect
   - What's unclear: Насколько интенсивно будут обновляться данные
   - Recommendation: В фазе 1 — простой fetch. SWR можно добавить позже если нужно кэширование/ревалидация

3. **Alembic vs create_all при первом запуске**
   - What we know: create_all проще для старта, Alembic нужен для миграций
   - Recommendation: Начать с Alembic сразу — будет нужен в следующих фазах, лучше настроить один раз

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework (backend) | pytest 8.x + pytest-asyncio + httpx (AsyncClient) |
| Framework (frontend) | Vitest (бандлится с Next.js) или Jest |
| Config file (backend) | `backend/pyproject.toml` или `backend/pytest.ini` |
| Config file (frontend) | `frontend/vitest.config.ts` |
| Quick run command (back) | `cd backend && python -m pytest tests/ -x --timeout=10` |
| Quick run command (front) | `cd frontend && npx vitest run --reporter=verbose` |
| Full suite command | `cd backend && python -m pytest tests/ -v && cd ../frontend && npx vitest run` |

### Phase Requirements -> Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| INPUT-01 | POST /api/notes/ создаёт заметку | integration | `pytest tests/test_notes.py::test_create_note -x` | -- Wave 0 |
| INPUT-02 | Заметка привязывается к project_id | integration | `pytest tests/test_notes.py::test_note_with_project -x` | -- Wave 0 |
| PROJ-01 | POST /api/projects/ создаёт проект | integration | `pytest tests/test_projects.py::test_create_project -x` | -- Wave 0 |
| PROJ-02 | GET /api/projects/ возвращает список | integration | `pytest tests/test_projects.py::test_list_projects -x` | -- Wave 0 |
| PROJ-03 | POST /api/projects/{id}/select-today | integration | `pytest tests/test_projects.py::test_select_today -x` | -- Wave 0 |
| MEM-01 | Данные сохраняются между перезапусками | integration | `pytest tests/test_persistence.py -x` | -- Wave 0 |

### Sampling Rate
- **Per task commit:** `cd backend && python -m pytest tests/ -x --timeout=10`
- **Per wave merge:** Full suite (backend + frontend)
- **Phase gate:** Все тесты зелёные перед /gsd:verify-work

### Wave 0 Gaps
- [ ] `backend/tests/conftest.py` — async test fixtures (test DB, test client)
- [ ] `backend/tests/test_projects.py` — CRUD проектов
- [ ] `backend/tests/test_notes.py` — CRUD заметок
- [ ] `backend/tests/test_persistence.py` — сохранение между сессиями
- [ ] Framework install: `pip install pytest pytest-asyncio httpx`
- [ ] `frontend/vitest.config.ts` — если нужны unit-тесты компонентов

## Sources

### Primary (HIGH confidence)
- [SQLAlchemy 2.0 SQLite docs](https://docs.sqlalchemy.org/en/20/dialects/sqlite.html) — WAL mode, async setup
- [SQLAlchemy 2.0 Async docs](https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html) — async sessions, expire_on_commit
- [Next.js rewrites docs](https://nextjs.org/docs/app/api-reference/config/next-config-js/rewrites) — proxy configuration
- [Next.js 16 upgrade guide](https://nextjs.org/docs/app/guides/upgrading/version-16) — breaking changes reference
- [Tailwind CSS v4.0 blog](https://tailwindcss.com/blog/tailwindcss-v4) — CSS-first config, changes from v3
- [FastAPI SQL databases tutorial](https://fastapi.tiangolo.com/tutorial/sql-databases/) — recommended patterns
- [shadcn/ui Next.js installation](https://ui.shadcn.com/docs/installation/next) — setup guide

### Secondary (MEDIUM confidence)
- [concurrently npm](https://www.npmjs.com/package/concurrently) — parallel scripts
- [Sonner comparison](https://blog.logrocket.com/react-toast-libraries-compared-2025/) — toast library selection
- [aiosqlite PyPI](https://pypi.org/project/aiosqlite/) — async SQLite driver

### Tertiary (LOW confidence)
- WebSearch results about Next.js 16 vs 15 choice — recommendation based on analysis, not official guidance

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — все технологии определены пользователем, версии проверены
- Architecture: HIGH — паттерны из официальной документации FastAPI и Next.js
- Pitfalls: HIGH — подтверждены множественными источниками и документацией
- Validation: MEDIUM — тестовая стратегия стандартная, но конкретная конфигурация зависит от реализации

**Research date:** 2026-03-09
**Valid until:** 2026-04-09 (стабильный стек, все технологии в LTS/stable)
