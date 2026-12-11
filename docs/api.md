# API — Sport RPG

Base URL: `/api`

Формат: JSON. Аутентификация на MVP отсутствует — пользователь идентифицируется
по `device_id`, который клиент передаёт в заголовке `X-Device-Id` (UUID).
Бэкенд находит или создаёт пользователя по этому заголовку.

Все ошибки возвращаются в едином формате:

```json
{"detail": "текст ошибки"}
Персонаж
POST /api/characters
Создать персонажа для текущего устройства. Если персонаж уже есть — вернуть его.

Headers: X-Device-Id: <uuid>

Body:

json
{
  "name": "Артур",
  "strength_mode": "calories"
}
name — обязательное, 1–50 символов.

strength_mode — calories (default) или exercises.

Response 201 (или 200, если уже был):

json
{
  "id": "uuid",
  "name": "Артур",
  "strength_mode": "calories",
  "levels": {"endurance": 1, "strength": 0, "intellect": 0},
  "xp": {"endurance": 500, "strength": 0, "intellect": 0},
  "current_node_id": null,
  "distance_walked_m": 0,
  "progress_percent": 0.0
}
GET /api/characters/me
Текущий персонаж + вычисленные уровни, лимит и остаток на сегодня.

Headers: X-Device-Id: <uuid>

Response 200:

json
{
  "id": "uuid",
  "name": "Артур",
  "strength_mode": "calories",
  "levels": {"endurance": 2, "strength": 1, "intellect": 1},
  "xp": {"endurance": 2100, "strength": 600, "intellect": 700},
  "current_node_id": 3,
  "distance_walked_m": 1200,
  "progress_percent": 1.2,
  "today": {
    "date": "2026-11-26",
    "steps": 3000,
    "daily_limit_m": 700,
    "daily_limit_penalty_m": -200,
    "effective_limit_m": 500,
    "distance_walked_today_m": 150,
    "remaining_today_m": 350,
    "available_from_steps_m": 500
  }
}
effective_limit_m = daily_limit_m + daily_limit_penalty_m (≥ 0).

remaining_today_m = max(0, effective_limit_m - distance_walked_today_m).

available_from_steps_m = min(steps_today * 0.7, effective_limit_m) — сколько
можно пройти по шагам сегодня.

Если на сегодня ещё нет daily_logs — блок today содержит нули/базовый лимит,
date = сегодня.

Дневные данные
POST /api/logs
Внести или обновить дневные данные за сегодня (upsert по (character_id, log_date)).
Начисляет XP по трём характеристикам.

Headers: X-Device-Id: <uuid>

Body:

json
{
  "steps": 3000,
  "calories_in": 2100,
  "calories_out": 2500,
  "exercises": {"pushups": 30, "pullups": 5},
  "pages_read": 25,
  "finished_book": false,
  "book_total_pages": 0
}
Все поля опциональны (default 0 / false / {}). log_date всегда — сегодня
(по часовому поясу сервера; позже добавим TZ клиента).

Response 200:

json
{
  "log_date": "2026-11-26",
  "gained_xp": {"endurance": 3000, "strength": 400, "intellect": 25},
  "levels": {"endurance": 2, "strength": 1, "intellect": 0},
  "today": {
    "daily_limit_m": 700,
    "daily_limit_penalty_m": 0,
    "effective_limit_m": 700,
    "distance_walked_today_m": 0,
    "remaining_today_m": 700,
    "available_from_steps_m": 700
  }
}
gained_xp.strength зависит от режима:

calories → max(0, calories_out - calories_in);

exercises → сумма reps * weight по STRENGTH_EXERCISES.

gained_xp.endurance = все шаги за день.

gained_xp.intellect = pages_read * PAGE_COEF + (finished_book ? book_total_pages * BOOK_BONUS_COEF : 0).

GET /api/logs/today
Текущая дневная запись (если есть).

Response 200: тот же объект, что и в POST /api/logs, либо null-поля,
если записи нет.

Карта
GET /api/map
Вся карта (список узлов). Для отрисовки карты на фронтенде.

Response 200:

json
{
  "total_distance_m": 100000,
  "nodes": [
    {"id": 1, "position_m": 500, "type": "event", "title": "Разбойники на дороге"},
    {"id": 2, "position_m": 1500, "type": "dialog", "title": "Старый мост"},
    ...
  ]
}
Полное содержимое payload здесь не отдаётся — только метаданные. Payload
отдаётся при запросе конкретного узла (чтобы не палить эффекты заранее).

GET /api/map/nodes/{node_id}
Конкретный узел с вариантами, отфильтрованными по доступности для текущего
персонажа.

Headers: X-Device-Id: <uuid>

Response 200:

json
{
  "id": 1,
  "position_m": 500,
  "type": "event",
  "title": "Разбойники на дороге",
  "description": "На пути встали трое с дубинами.",
  "choices": [
    {
      "id": "fight",
      "label": "Победить силой",
      "requirement": {"stat": "strength", "min": 5},
      "available": true,
      "current_value": 6
    },
    {
      "id": "talk",
      "label": "Уговорить интеллектом",
      "requirement": {"stat": "intellect", "min": 4},
      "available": false,
      "current_value": 2
    }
  ],
  "fallback": null,
  "can_reach": true,
  "distance_needed_m": 500,
  "remaining_today_m": 700
}
choices содержит все обычные варианты с флагом available.

fallback заполняется, только если ни один обычный вариант недоступен.

can_reach = distance_needed_m <= remaining_today_m.

distance_needed_m = расстояние от текущей позиции персонажа до этого узла.

POST /api/nodes/{node_id}/complete
Пройти узел, выбрав вариант.

Headers: X-Device-Id: <uuid>

Body:

json
{"choice_id": "fight"}
Response 200:

json
{
  "node_id": 1,
  "choice_id": "fight",
  "applied_effects": [
    {"type": "endurance_xp", "value": 200},
    {"type": "daily_limit_penalty_m", "value": -300}
  ],
  "character": {
    "current_node_id": 1,
    "distance_walked_m": 500,
    "levels": {"endurance": 3, "strength": 1, "intellect": 0},
    "xp": {"endurance": 3300, "strength": 600, "intellect": 200}
  },
  "today": {
    "effective_limit_m": 400,
    "distance_walked_today_m": 500,
    "remaining_today_m": 0
  }
}
Ошибки:

400 — choice_id не существует в узле / не передан.

403 — вариант недоступен (не хватает характеристики).

409 — узел уже пройден.

422 — узел недостижим (не хватает остатка расстояния сегодня).

Логика применения:

Проверить, что узел ещё не пройден.

Проверить, что distance_needed_m <= remaining_today_m.

Проверить requirement выбранного варианта (если есть).

Списать расстояние: distance_walked_today_m += distance_needed_m,
characters.distance_walked_m += distance_needed_m.

Применить эффекты:

endurance_xp → characters.endurance_xp += value;

daily_limit_penalty_m → daily_logs.daily_limit_penalty_m += value (value < 0);

halve_remaining_limit → daily_logs.distance_walked_today_m += remaining_today_m / 2
(эквивалентно делению остатка на 2).

Записать character_node_progress.

Обновить characters.current_node_id.

Вернуть новое состояние.

Здоровье сервиса
GET /health
Response 200: {"status": "ok"}

Примечания
Все даты — ISO 8601. log_date — YYYY-MM-DD.

Денежные/дистанционные значения — NUMERIC, отдаём как числа.

X-Device-Id обязателен для всех эндпоинтов, кроме /health и /api/map.

Для /api/map/nodes/{id} и /api/nodes/{id}/complete при отсутствии персонажа — 404.
```
