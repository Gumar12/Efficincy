---
phase: 01-foundation-and-data
plan: 02
subsystem: ui, frontend
tags: [nextjs, react, tailwind-v4, shadcn-ui, sonner, lucide-react, typescript]

# Dependency graph
requires:
  - phase: 01-foundation-and-data/01
    provides: "FastAPI REST API с CRUD для проектов, заметок, сессий"
provides:
  - "Next.js 15 каркас с App Router и Tailwind CSS v4"
  - "Типизированный API клиент для всех CRUD операций"
  - "Layout с хедером и табами (Проекты, Заметки)"
  - "Страница проектов с карточками в сетке, модалкой создания/редактирования"
  - "Выбор проекта на сегодня через клик с визуальной подсветкой"
  - "Empty state для пустого списка проектов"
  - "Toast уведомления через Sonner"
affects: [01-03-PLAN, 02-AI-ядро]

# Tech tracking
tech-stack:
  added: [next.js-15, react-19, tailwindcss-v4, shadcn-ui, sonner, lucide-react, tw-animate-css, class-variance-authority, base-ui-react, clsx, tailwind-merge, pnpm]
  patterns: [next-rewrites-api-proxy, typed-fetch-wrapper, client-components-with-use-client, shadcn-ui-base-nova-style]

key-files:
  created:
    - frontend/src/types/index.ts
    - frontend/src/lib/api.ts
    - frontend/src/components/layout/header.tsx
    - frontend/src/app/layout.tsx
    - frontend/src/app/page.tsx
    - frontend/src/app/projects/page.tsx
    - frontend/src/app/notes/page.tsx
    - frontend/src/components/projects/project-card.tsx
    - frontend/src/components/projects/project-grid.tsx
    - frontend/src/components/projects/project-dialog.tsx
    - frontend/src/components/projects/empty-state.tsx
    - frontend/next.config.ts
    - frontend/package.json
  modified: []

key-decisions:
  - "Используется pnpm как менеджер пакетов (установлен глобально, стандарт для Next.js)"
  - "shadcn/ui в стиле base-nova с @base-ui/react вместо radix-ui"
  - "8 предустановленных цветов для проектов (blue, emerald, amber, red, violet, pink, cyan, orange)"
  - "window.confirm для подтверждения удаления (минимализм, без кастомного диалога)"
  - "Относительные даты в карточках (сегодня, вчера, N дн./нед./мес. назад)"

patterns-established:
  - "API proxy через Next.js rewrites: /api/* -> http://127.0.0.1:8000/api/*"
  - "Typed fetch wrapper: request<T>(url, options) с обработкой ошибок и JSON"
  - "Client components pattern: 'use client' + useEffect + useState для data fetching"
  - "Refresh after mutation: fetchProjects() вызывается после create/update/delete"
  - "Loading skeleton pattern: animate-pulse для состояния загрузки"

requirements-completed: [PROJ-01, PROJ-02, PROJ-03]

# Metrics
duration: 27min
completed: 2026-03-09
---

# Phase 1 Plan 2: Frontend Summary

**Next.js 15 каркас с shadcn/ui, страница проектов с карточками в сетке, модалка CRUD, выбор на сегодня, typed API клиент**

## Performance

- **Duration:** 27 min
- **Started:** 2026-03-09T14:58:41Z
- **Completed:** 2026-03-09T15:25:47Z
- **Tasks:** 2
- **Files modified:** 31+

## Accomplishments
- Полный каркас Next.js 15 с Tailwind CSS v4, shadcn/ui, Sonner, Lucide
- Типизированный API клиент для проектов и заметок с обработкой ошибок
- Layout с хедером DayPilot и табами (Проекты, Заметки)
- Страница проектов с карточками в адаптивной сетке (1-2-3 колонки)
- Модалка создания/редактирования с выбором цвета из 8 пресетов
- Выбор проекта на сегодня кликом с визуальной подсветкой (ring-2 ring-blue-500)
- Empty state с призывом к действию для первого проекта

## Task Commits

Каждая задача закоммичена атомарно:

1. **Task 1: Каркас Next.js + типы + API клиент + layout с табами** - `09060f1` (feat)
2. **Task 2: Страница проектов - карточки, сетка, модалка, выбор на сегодня, empty state** - `c6d8363` (feat)

## Files Created/Modified
- `frontend/package.json` - Next.js проект с pnpm, все зависимости
- `frontend/next.config.ts` - API proxy rewrites на FastAPI бэкенд
- `frontend/src/types/index.ts` - TypeScript типы: Project, Note, ProjectCreate, NoteCreate
- `frontend/src/lib/api.ts` - Типизированный API клиент с fetch wrapper
- `frontend/src/lib/utils.ts` - cn() утилита для classNames (shadcn)
- `frontend/src/app/layout.tsx` - Root layout с Header, Toaster, lang="ru"
- `frontend/src/app/page.tsx` - Redirect на /projects
- `frontend/src/app/globals.css` - Tailwind v4 CSS с shadcn variables
- `frontend/src/components/layout/header.tsx` - Хедер с DayPilot и табами
- `frontend/src/components/ui/*.tsx` - shadcn компоненты (button, card, dialog, input, select, textarea)
- `frontend/src/app/projects/page.tsx` - Страница проектов
- `frontend/src/components/projects/project-card.tsx` - Карточка проекта с цветом, заметками, датами
- `frontend/src/components/projects/project-grid.tsx` - Сетка проектов с загрузкой и empty state
- `frontend/src/components/projects/project-dialog.tsx` - Модалка создания/редактирования
- `frontend/src/components/projects/empty-state.tsx` - Пустое состояние
- `frontend/src/app/notes/page.tsx` - Заглушка страницы заметок

## Decisions Made
- Установлен pnpm глобально (не был доступен по умолчанию)
- shadcn/ui сгенерировал base-nova стиль с @base-ui/react вместо radix-ui
- Удалён import `shadcn/tailwind.css` из globals.css (пакет не содержит этот файл)
- window.confirm для подтверждения удаления — минимализм без кастомного диалога
- 8 пресетных цветов для проектов вместо произвольного color picker

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Установка pnpm глобально**
- **Found during:** Task 1
- **Issue:** pnpm не установлен в системе, create-next-app с --use-pnpm падает
- **Fix:** npm install -g pnpm
- **Verification:** create-next-app завершился успешно

**2. [Rule 3 - Blocking] Установка недостающих shadcn зависимостей**
- **Found during:** Task 1
- **Issue:** shadcn init не установил clsx, tailwind-merge, tw-animate-css, @base-ui/react, class-variance-authority
- **Fix:** pnpm add для каждого пакета
- **Verification:** pnpm build проходит без ошибок

**3. [Rule 1 - Bug] Удалён нерабочий CSS import**
- **Found during:** Task 1
- **Issue:** `@import "shadcn/tailwind.css"` в globals.css ссылается на несуществующий файл
- **Fix:** Удалён import (CSS-переменные shadcn уже определены в globals.css)
- **Verification:** pnpm build проходит без ошибок

---

**Total deviations:** 3 auto-fixed (1 bug, 2 blocking)
**Impact on plan:** Все исправления необходимы для работоспособности. Без изменения скоупа.

## Issues Encountered
- create-next-app создал внутренний .git репозиторий — удалён перед коммитом чтобы frontend/ вошёл в основной репозиторий
- React Compiler prompt потребовал stdin pipe ('no') при создании проекта

## User Setup Required

None - внешняя конфигурация сервисов не требуется.

## Next Phase Readiness
- Frontend каркас полностью готов для добавления страницы заметок (план 01-03)
- API клиент уже содержит методы для notes CRUD
- Страница /notes создана как заглушка, готова к наполнению
- shadcn/ui компоненты (textarea, select) уже установлены для формы заметок

---
*Phase: 01-foundation-and-data*
*Completed: 2026-03-09*
