from app.models.character import Character
from app.models.daily_log import DailyLog
from app import game_config as cfg

def get_character_levels(char: Character) -> dict[str, int]:
    """Возвращает текущие уровни характеристик."""
    return {
        "endurance": cfg.endurance_level(char.endurance_xp),
        "strength": cfg.strength_level(char.strength_xp),
        "intellect": cfg.intellect_level(char.intellect_xp),
    }

def get_today_stats(char: Character, log: DailyLog | None, current_date) -> dict:
    """Считает всю математику на сегодня."""
    levels = get_character_levels(char)
    end_level = levels["endurance"]
    
    base_limit = cfg.daily_limit_m(end_level)
    
    penalty = float(log.daily_limit_penalty_m) if log else 0.0
    eff_limit = cfg.effective_daily_limit_m(end_level, penalty)
    
    walked_today = float(log.distance_walked_today_m) if log else 0.0
    steps_today = log.steps if log else 0
    
    remaining = cfg.remaining_today_m(eff_limit, walked_today)
    avail_from_steps = cfg.available_from_steps_m(steps_today, eff_limit)
    
    return {
        "date": current_date,
        "steps": steps_today,
        "daily_limit_m": base_limit,
        "daily_limit_penalty_m": penalty,
        "effective_limit_m": eff_limit,
        "distance_walked_today_m": walked_today,
        "remaining_today_m": remaining,
        "available_from_steps_m": avail_from_steps,
    }