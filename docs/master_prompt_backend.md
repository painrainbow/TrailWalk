Привет! Мы разрабатываем проект TrailWalk.
Это PWA-приложение (мобильный сайт, открывающийся как приложение) для мотивации заниматься спортом в формате RPG-игры.
Пользователь вводит свои реальные данные (шаги, калории, чтение), они конвертируются в характеристики персонажа (Выносливость, Сила, Интеллект). Персонаж идет по фиксированной карте длиной 100 км, проходя узлы с выборами.

Стек:

- Frontend: Vite + React (PWA, пока без офлайна). Пока не начат.
- Backend: FastAPI (Python 3.14), SQLAlchemy (async), asyncpg, Alembic, PostgreSQL (база данных trailwalk).
- Идентификация: по заголовку X-Device-Id (UUID).

У нас уже настроен бэкенд. Вот его текущая структура и логика:

1. `backend/app/game_config.py` — Единый конфиг баланса.

- Уровни: `level = floor(sqrt(xp / BASE))`. BASE = 500 для всех трех характеристик.
- Выносливость: XP = все шаги. Дневной лимит метров: `BASE_LIMIT_M (300) + level * LIMIT_PER_LEVEL_M (200)`. Конвертация шагов в метры: `min(steps * 0.7, limit)`.
- Сила: дефицит калорий (calories_out - calories_in) ИЛИ упражнения (отжимания=1, подтягивания=3, приседания=1, планка(сек)=0.5).
- Интеллект: страницы _ 1.0 + бонус за книгу (всего_страниц _ 0.5).

2. `backend/app/database.py` — Async engine и Base.

3. Модели (`backend/app/models/`):

- `User` (id, device_id, created_at)
- `Character` (user_id, name, strength_mode, endurance_xp, strength_xp, intellect_xp, current_node_id, distance_walked_m)
- `DailyLog` (character_id, log_date, steps, calories_in, calories_out, exercises(JSONB), pages_read, finished_book, book_total_pages, daily_limit_penalty_m, distance_walked_today_m)
- `MapNode` (id, position_m, type, title, description, payload(JSONB))
- `CharacterNodeProgress` (character_id, node_id, choice_id, completed_at)

4. Сервисы (`backend/app/services/`):

- `progression.py`: считает уровни, дневной лимит (с учетом штрафов), остаток на сегодня, доступно из шагов.
- `logs.py`: применяет дневные данные, начисляет XP.
- `nodes.py`: фильтрует доступные варианты в узле (по статам) и применяет эффекты узлов.

5. Схемы Pydantic (`backend/app/schemas/`): `character.py`, `log.py`, `map.py`.

6. Роутеры (`backend/app/routers/`):

- `characters.py`: POST /api/characters (создание), GET /api/characters/me (профиль).
- `logs.py`: POST /api/logs (ввод шагов/калорий/чтения).
- `map.py`: GET /api/map (список узлов), GET /api/map/nodes/{id} (детали узла и доступность), POST /api/map/nodes/{id}/complete (прохождение узла).

7. Логика карты: В `payload` узла лежит `choices` (варианты с требованием стата и эффектами) и `fallback` (если ни один стат не дотягивает). Эффекты: `endurance_xp` (+ опыта), `daily_limit_penalty_m` (минус лимит на сегодня), `halve_remaining_limit` (урезать остаток дистанции вдвое).

8. `backend/seed_map.py` — скрипт для наполнения базы тестовыми узлами (уже запущен).

Что мы сделали: Проверили через Swagger, что персонаж создается, логи вводятся, XP растет, а узлы успешно проходятся. Бэкенд (MVP) полностью готов.

ЧТО ДЕЛАТЬ ДАЛЬШЕ (наш следующий шаг):
Начать разработку Frontend на Vite + React. Нужно сделать мобильный интерфейс (PWA), экран онбординга (создание персонажа), экран ввода дневных данных и экран карты с возможностью кликать по узлам и проходить их. Стилистика — темная, игровая, с использованием Tailwind CSS.

Пожалуйста, подтверди, что ты прочитал контекст, и предложи структуру файлов для фронтенда (Vite + React). Мы начнем с его инициализации и настройки.
