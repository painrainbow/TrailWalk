"""
Единый источник правды по балансу игры.

Все числа, коэффициенты и формулы, которые влияют на геймплей, живут здесь.
Меняем баланс — правим только этот файл.

Уровни характеристик НЕ хранятся в БД: вычисляются из XP на лету.
"""

from __future__ import annotations

import math
from typing import Final


# ============================================================================
# ХАРАКТЕРИСТИКИ: ОБЩАЯ ФОРМУЛА УРОВНЯ
# ============================================================================
#
#   level(xp) = floor(sqrt(xp / BASE))
#   xp_needed_for_level(n) = BASE * n^2
#
# BASE задаётся отдельно для каждой характеристики.

# Порог XP для уровня 1 (и база квадратичной формулы) для выносливости.
ENDURANCE_XP_BASE: Final[int] = 500
# => уровни: 500, 2000, 4500, 8000, 12500, ...

# Порог XP для уровня 1 для силы.
STRENGTH_XP_BASE: Final[int] = 500

# Порог XP для уровня 1 для интеллекта.
INTELLECT_XP_BASE: Final[int] = 500


# ============================================================================
# ВЫНОСЛИВОСТЬ И ДВИЖЕНИЕ
# ============================================================================

# Длина шага в метрах (конвертация шагов в расстояние).
STEP_LENGTH_M: Final[float] = 1

# Стартовый дневной лимит расстояния (при уровне 0).
BASE_LIMIT_M: Final[float] = 300.0

# Прибавка к дневному лимиту за каждый уровень выносливости.
LIMIT_PER_LEVEL_M: Final[float] = 200.0


# ============================================================================
# СИЛА
# ============================================================================

# Веса упражнений: сколько очков силы даёт одно повторение (или секунда).
# Используется, когда characters.strength_mode == "exercises".
STRENGTH_EXERCISES: Final[dict[str, float]] = {
    "pushups": 1.0,      # отжимания, за повтор
    "pullups": 3.0,      # подтягивания, за повтор
    "squats": 1.0,       # приседания, за повтор
    "plank_sec": 0.5,    # планка, за секунду
}

# Допустимые режимы силы.
STRENGTH_MODES: Final[tuple[str, ...]] = ("calories", "exercises")


# ============================================================================
# ИНТЕЛЛЕКТ
# ============================================================================

# Очков интеллекта за одну прочитанную страницу.
PAGE_COEF: Final[float] = 1.0

# Бонус за завершённую книгу: book_total_pages * BOOK_BONUS_COEF.
BOOK_BONUS_COEF: Final[float] = 0.5


# ============================================================================
# КАРТА
# ============================================================================

# Общая длина карты в метрах (100 км).
TOTAL_MAP_DISTANCE_M: Final[float] = 100_000.0


# ============================================================================
# ФУНКЦИИ РАСЧЁТА
# ============================================================================


def xp_to_level(xp: int | float, base: int) -> int:
    """Уровень характеристики из накопленного XP.

    level = floor(sqrt(xp / base)). Отрицательный xp трактуется как 0.
    """
    if xp <= 0:
        return 0
    return int(math.isqrt(int(xp) // base)) if base > 0 else 0


def xp_needed_for_level(level: int, base: int) -> int:
    """Сколько всего XP нужно, чтобы достичь указанного уровня."""
    if level <= 0:
        return 0
    return base * level * level


def endurance_level(endurance_xp: int) -> int:
    return xp_to_level(endurance_xp, ENDURANCE_XP_BASE)


def strength_level(strength_xp: int) -> int:
    return xp_to_level(strength_xp, STRENGTH_XP_BASE)


def intellect_level(intellect_xp: int) -> int:
    return xp_to_level(intellect_xp, INTELLECT_XP_BASE)


def daily_limit_m(endurance_lvl: int) -> float:
    """Базовый дневной лимит расстояния по уровню выносливости (без штрафов)."""
    return BASE_LIMIT_M + endurance_lvl * LIMIT_PER_LEVEL_M


def effective_daily_limit_m(endurance_lvl: int, penalty_m: float) -> float:
    """Дневной лимит с учётом штрафов дня. Не может быть отрицательным."""
    return max(0.0, daily_limit_m(endurance_lvl) + penalty_m)


def remaining_today_m(effective_limit: float, distance_walked_today_m: float) -> float:
    """Сколько ещё можно пройти сегодня."""
    return max(0.0, effective_limit - distance_walked_today_m)


def available_from_steps_m(steps: int, effective_limit: float) -> float:
    """Сколько расстояния дают сегодняшние шаги (в пределах лимита)."""
    if steps <= 0:
        return 0.0
    return min(steps * STEP_LENGTH_M, effective_limit)


def strength_xp_from_calories(calories_in: int, calories_out: int) -> float:
    """XP силы в режиме 'calories': дефицит калорий (не меньше 0)."""
    return float(max(0, calories_out - calories_in))


def strength_xp_from_exercises(exercises: dict[str, float]) -> float:
    """XP силы в режиме 'exercises': сумма повторений * вес упражнения."""
    total = 0.0
    for name, reps in exercises.items():
        weight = STRENGTH_EXERCISES.get(name)
        if weight is None:
            continue  # неизвестное упражнение игнорируем
        total += float(reps) * weight
    return total


def intellect_xp_for_day(
    pages_read: int,
    finished_book: bool,
    book_total_pages: int,
) -> float:
    """XP интеллекта за день: страницы + бонус за завершённую книгу."""
    xp = max(0, pages_read) * PAGE_COEF
    if finished_book and book_total_pages > 0:
        xp += book_total_pages * BOOK_BONUS_COEF
    return xp