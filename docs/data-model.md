# Data Model — Sport RPG

PostgreSQL. Все таблицы описаны для MVP. Уровни характеристик **не хранятся** —
вычисляются из XP на лету. Идентификация пользователя на MVP — анонимный `device_id`.

## users

| поле       | тип         | ограничения                   | заметка                            |
| ---------- | ----------- | ----------------------------- | ---------------------------------- |
| id         | UUID        | PK, default gen_random_uuid() |                                    |
| device_id  | TEXT        | UNIQUE, NOT NULL              | анонимный идентификатор устройства |
| created_at | TIMESTAMPTZ | NOT NULL, default now()       |                                    |

Регистрация (email, password_hash) добавляется позже — поля заведём тогда.

## characters

| поле              | тип         | ограничения                     | заметка                            |
| ----------------- | ----------- | ------------------------------- | ---------------------------------- |
| id                | UUID        | PK                              |                                    |
| user_id           | UUID        | FK → users.id, UNIQUE, NOT NULL | один персонаж на пользователя      |
| name              | TEXT        | NOT NULL                        | имя персонажа                      |
| strength_mode     | TEXT        | NOT NULL, default 'calories'    | `calories` / `exercises`           |
| endurance_xp      | INT         | NOT NULL, default 0             | накопленный XP выносливости        |
| strength_xp       | INT         | NOT NULL, default 0             | накопленный XP силы                |
| intellect_xp      | INT         | NOT NULL, default 0             | накопленный XP интеллекта          |
| current_node_id   | INT         | FK → map_nodes.id, NULL         | где сейчас на карте (NULL = старт) |
| distance_walked_m | NUMERIC     | NOT NULL, default 0             | накопленное пройденное расстояние  |
| created_at        | TIMESTAMPTZ | NOT NULL, default now()         |                                    |

Индексы:

- UNIQUE на `user_id`.
- INDEX на `current_node_id`.

## daily_logs

Одна запись на персонажа в день. Уникальный индекс `(character_id, log_date)`.

| поле                    | тип         | ограничения                  | заметка                              |
| ----------------------- | ----------- | ---------------------------- | ------------------------------------ |
| id                      | UUID        | PK                           |                                      |
| character_id            | UUID        | FK → characters.id, NOT NULL |                                      |
| log_date                | DATE        | NOT NULL                     | дата                                 |
| steps                   | INT         | NOT NULL, default 0          | шаги за день                         |
| calories_in             | INT         | NOT NULL, default 0          | съеденные ккал                       |
| calories_out            | INT         | NOT NULL, default 0          | потраченные ккал                     |
| exercises               | JSONB       | NOT NULL, default '{}'       | `{"pushups": 30, "pullups": 5}`      |
| pages_read              | INT         | NOT NULL, default 0          | прочитанные страницы                 |
| finished_book           | BOOL        | NOT NULL, default false      | закончил книгу сегодня               |
| book_total_pages        | INT         | NOT NULL, default 0          | страниц в книге (если finished_book) |
| daily_limit_penalty_m   | NUMERIC     | NOT NULL, default 0          | сумма штрафов лимита за день (≤ 0)   |
| distance_walked_today_m | NUMERIC     | NOT NULL, default 0          | сколько уже прошёл сегодня по узлам  |
| created_at              | TIMESTAMPTZ | NOT NULL, default now()      |                                      |

Индексы:

- UNIQUE `(character_id, log_date)`.

> `distance_walked_today_m` — именно «пройдено по узлам сегодня». Накопленное
> за всё время — в `characters.distance_walked_m`.

## map_nodes

Фиксированная карта 100 000 м. Заполняется seed-скриптом.

| поле        | тип     | ограничения            | заметка                                       |
| ----------- | ------- | ---------------------- | --------------------------------------------- |
| id          | INT     | PK                     | порядковый номер узла                         |
| position_m  | NUMERIC | NOT NULL               | позиция на карте в метрах (0…100000)          |
| type        | TEXT    | NOT NULL               | `event` / `dialog` / `upgrade` / `boss` / ... |
| title       | TEXT    | NOT NULL               |                                               |
| description | TEXT    | NOT NULL               |                                               |
| payload     | JSONB   | NOT NULL, default '{}' | choices + fallback (см. ниже)                 |

Индекс: INDEX на `position_m` (для поиска узлов по пути).

### Структура payload

```json
{
  "choices": [
    {
      "id": "fight",
      "label": "Победить силой",
      "requirement": {"stat": "strength", "min": 5},
      "effects": [
        {"type": "endurance_xp", "value": 200},
        {"type": "daily_limit_penalty_m", "value": -300}
      ]
    },
    {
      "id": "talk",
      "label": "Уговорить интеллектом",
      "requirement": {"stat": "intellect", "min": 4},
      "effects": []
    }
  ],
  "fallback": {
    "id": "flee",
    "label": "Убежать",
    "effects": [
      {"type": "halve_remaining_limit"}
    ]
  }
}

Типы эффектов:

endurance_xp — начислить XP выносливости (value > 0).

daily_limit_penalty_m — штраф к дневному лимиту (value < 0), на сегодня.

halve_remaining_limit — разделить текущий остаток лимита на 2 (value не нужен).

requirement — проверяется на бэкенде. stat ∈ strength / intellect / endurance.
Если requirement отсутствует — вариант доступен всегда (но такие лучше не делать,
кроме fallback).

character_node_progress
Пройденные узлы. Защищает от повторного прохождения.

поле	тип	ограничения	заметка
character_id	UUID	FK → characters.id, NOT NULL
node_id	INT	FK → map_nodes.id, NOT NULL
choice_id	TEXT	NOT NULL	какой вариант выбран
completed_at	TIMESTAMPTZ	NOT NULL, default now()
PK: (character_id, node_id).

Связи (ER-сводка)

users 1──1 characters
characters 1──N daily_logs
characters 1──N character_node_progress
map_nodes 1──N character_node_progress
characters N──1 map_nodes (current_node_id)

Правила, которые обеспечивает БД
Один персонаж на пользователя (UNIQUE на characters.user_id).

Одна дневная запись на персонажа (UNIQUE (character_id, log_date)).

Узел нельзя пройти дважды (PK (character_id, node_id)).

XP не может быть отрицательным (проверка на уровне приложения; можно добавить CHECK).

Что НЕ хранится
Уровни характеристик — вычисляются: floor(sqrt(xp / BASE)).

Дневной лимит — вычисляется: BASE_LIMIT_M + level * LIMIT_PER_LEVEL_M + penalty.

Доступный остаток на сегодня — вычисляется: limit - distance_walked_today_m.

Прогресс в процентах по карте — вычисляется из distance_walked_m / 100000.
```
