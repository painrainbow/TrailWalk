from app.models.character import Character
from app.models.daily_log import DailyLog
from app import game_config as cfg

def apply_daily_log(char: Character, log: DailyLog, data: dict) -> dict:
    """Начисляет XP и обновляет лимиты, но НЕ двигает персонажа по карте."""
    
    gained_endurance = data.get("steps", 0)
    
    if char.strength_mode == "calories":
        gained_strength = int(cfg.strength_xp_from_calories(
            data.get("calories_in", 0), data.get("calories_out", 0)
        ))
    else:
        gained_strength = int(cfg.strength_xp_from_exercises(
            data.get("exercises", {})
        ))
        
    gained_intellect = int(cfg.intellect_xp_for_day(
        data.get("pages_read", 0),
        data.get("finished_book", False),
        data.get("book_total_pages", 0)
    ))
    
    char.endurance_xp += gained_endurance
    char.strength_xp += gained_strength
    char.intellect_xp += gained_intellect
    
    log.steps = data.get("steps", 0)
    log.calories_in = data.get("calories_in", 0)
    log.calories_out = data.get("calories_out", 0)
    log.exercises = data.get("exercises", {})
    log.pages_read = data.get("pages_read", 0)
    log.finished_book = data.get("finished_book", False)
    log.book_total_pages = data.get("book_total_pages", 0)
    
    return {
        "endurance": gained_endurance,
        "strength": gained_strength,
        "intellect": gained_intellect
    }