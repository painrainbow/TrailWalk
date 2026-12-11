from app.models.character import Character
from app.models.daily_log import DailyLog
from app.models.map_node import MapNode
from app import game_config as cfg

def get_node_choices_for_character(node: MapNode, char: Character) -> tuple[list[dict], dict | None]:
    """Определяет, какие варианты доступны персонажу."""
    levels = {
        "endurance": cfg.endurance_level(char.endurance_xp),
        "strength": cfg.strength_level(char.strength_xp),
        "intellect": cfg.intellect_level(char.intellect_xp),
    }
    
    payload = node.payload or {}
    choices = payload.get("choices", [])
    fallback = payload.get("fallback", None)
    
    processed_choices = []
    any_available = False
    
    for choice in choices:
        req = choice.get("requirement")
        available = True
        current_val = 0
        
        if req:
            stat = req.get("stat")
            min_val = req.get("min", 0)
            current_val = levels.get(stat, 0)
            available = current_val >= min_val
            
        if available:
            any_available = True
            
        processed_choices.append({
            "id": choice["id"],
            "label": choice["label"],
            "requirement": req,
            "available": available,
            "current_value": current_val
        })
        
    # Если ни один вариант не доступен, отдаем fallback
    if not any_available:
        return [], fallback
        
    return processed_choices, None

def apply_node_effects(
    char: Character, 
    log: DailyLog, 
    choice_data: dict, 
    distance_needed: float
) -> list[dict]:
    """Списывает дистанцию и применяет эффекты."""
    # 1. Тратим дистанцию
    char.distance_walked_m = float(char.distance_walked_m) + distance_needed
    log.distance_walked_today_m = float(log.distance_walked_today_m) + distance_needed
    
    applied = []
    effects = choice_data.get("effects", [])
    
    # 2. Применяем эффекты
    for eff in effects:
        etype = eff.get("type")
        val = eff.get("value", 0)
        
        if etype == "endurance_xp":
            char.endurance_xp += val
            applied.append(eff)
            
        elif etype == "daily_limit_penalty_m":
            # val отрицательный
            log.daily_limit_penalty_m = float(log.daily_limit_penalty_m) + val
            applied.append(eff)
            
        elif etype == "halve_remaining_limit":
            # Считаем текущий остаток
            lvl = cfg.endurance_level(char.endurance_xp)
            eff_limit = cfg.effective_daily_limit_m(lvl, float(log.daily_limit_penalty_m))
            remaining = cfg.remaining_today_m(eff_limit, float(log.distance_walked_today_m))
            
            # Отрезаем половину остатка (увеличиваем пройденное)
            cut = remaining / 2.0
            log.distance_walked_today_m = float(log.distance_walked_today_m) + cut
            applied.append(eff)
            
    return applied