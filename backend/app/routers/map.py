from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_
from datetime import date

from app.database import get_session
from app.models.character import Character
from app.models.daily_log import DailyLog
from app.models.map_node import MapNode
from app.models.node_progress import CharacterNodeProgress
from app.models.user import User
from app.routers.characters import get_current_user
from app.schemas.map import MapResponse, NodeMapInfo, NodeDetailResponse, NodeChoiceResponse, CompleteNodeRequest
from app.services.nodes import get_node_choices_for_character, apply_node_effects
from app.services.progression import get_character_levels, get_today_stats
from app import game_config as cfg

router = APIRouter(prefix="/map", tags=["map"])

@router.get("", response_model=MapResponse)
async def get_map(session: AsyncSession = Depends(get_session), user: User = Depends(get_current_user)):
    res = await session.execute(select(MapNode).order_by(MapNode.position_m))
    nodes = res.scalars().all()
    
    return MapResponse(
        total_distance_m=cfg.TOTAL_MAP_DISTANCE_M,
        nodes=[NodeMapInfo(
            id=n.id, position_m=float(n.position_m), type=n.type, title=n.title
        ) for n in nodes]
    )

@router.get("/nodes/{node_id}", response_model=NodeDetailResponse)
async def get_node(
    node_id: int,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
):
    # Получаем узел
    res = await session.execute(select(MapNode).where(MapNode.id == node_id))
    node = res.scalars().first()
    if not node:
        raise HTTPException(status_code=404, detail="Node not found")
        
    # Получаем персонажа
    char_res = await session.execute(select(Character).where(Character.user_id == user.id))
    char = char_res.scalars().first()
    if not char:
        raise HTTPException(status_code=404, detail="Character not found")
        
    # Получаем лог
    today = date.today()
    log_res = await session.execute(
        select(DailyLog).where(DailyLog.character_id == char.id, DailyLog.log_date == today)
    )
    log = log_res.scalars().first()
    if not log:
        raise HTTPException(status_code=400, detail="No daily log for today. Enter your steps first.")

    # Считаем дистанцию
    current_pos = float(char.distance_walked_m)
    node_pos = float(node.position_m)
    dist_needed = max(0.0, node_pos - current_pos)
    
    # Доступность
    lvl = cfg.endurance_level(char.endurance_xp)
    eff_limit = cfg.effective_daily_limit_m(lvl, float(log.daily_limit_penalty_m))
    remaining = cfg.remaining_today_m(eff_limit, float(log.distance_walked_today_m))
    
    # Формируем варианты
    choices, fallback = get_node_choices_for_character(node, char)
    
    return NodeDetailResponse(
        id=node.id, position_m=node_pos, type=node.type, title=node.title, description=node.description,
        choices=[NodeChoiceResponse(**c) for c in choices],
        fallback=fallback,
        can_reach=dist_needed <= remaining,
        distance_needed_m=dist_needed,
        remaining_today_m=remaining
    )

@router.post("/nodes/{node_id}/complete")
async def complete_node(
    node_id: int,
    req: CompleteNodeRequest,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
):
    # 1. Проверяем узел
    res = await session.execute(select(MapNode).where(MapNode.id == node_id))
    node = res.scalars().first()
    if not node:
        raise HTTPException(status_code=404, detail="Node not found")
        
    # 2. Проверяем персонажа
    char_res = await session.execute(select(Character).where(Character.user_id == user.id))
    char = char_res.scalars().first()
    if not char:
        raise HTTPException(status_code=404, detail="Character not found")

    # 3. Проверяем, не проходил ли он уже этот узел
    prog_res = await session.execute(
        select(CharacterNodeProgress).where(
            CharacterNodeProgress.character_id == char.id,
            CharacterNodeProgress.node_id == node.id
        )
    )
    if prog_res.scalars().first():
        raise HTTPException(status_code=409, detail="Node already completed")

    # 4. Проверяем дневной лог (нужен для расчетов и списания)
    today = date.today()
    log_res = await session.execute(
        select(DailyLog).where(DailyLog.character_id == char.id, DailyLog.log_date == today)
    )
    log = log_res.scalars().first()
    if not log:
        raise HTTPException(status_code=400, detail="No daily log for today")

    # 5. Считаем, хватает ли дистанции
    current_pos = float(char.distance_walked_m)
    node_pos = float(node.position_m)
    dist_needed = max(0.0, node_pos - current_pos)
    
    lvl = cfg.endurance_level(char.endurance_xp)
    eff_limit = cfg.effective_daily_limit_m(lvl, float(log.daily_limit_penalty_m))
    remaining = cfg.remaining_today_m(eff_limit, float(log.distance_walked_today_m))
    
    if dist_needed > remaining:
        raise HTTPException(status_code=422, detail="Not enough distance remaining today")

    # 6. Ищем выбранный вариант (среди доступных или fallback)
    choices, fallback = get_node_choices_for_character(node, char)
    
    chosen_data = None
    if fallback and req.choice_id == fallback.get("id"):
        chosen_data = fallback
    else:
        for c in choices:
            if c["id"] == req.choice_id:
                if not c["available"]:
                    raise HTTPException(status_code=403, detail="Choice is not available")
                # Нам нужны полные данные эффектов, поэтому ищем в исходном payload
                payload_choices = node.payload.get("choices", [])
                chosen_data = next((pc for pc in payload_choices if pc["id"] == req.choice_id), None)
                break
                
    if not chosen_data:
        raise HTTPException(status_code=400, detail="Invalid choice_id")

    # 7. Применяем эффекты и списываем дистанцию
    applied_effects = apply_node_effects(char, log, chosen_data, dist_needed)

    # 8. Сохраняем прогресс
    progress = CharacterNodeProgress(
        character_id=char.id,
        node_id=node.id,
        choice_id=req.choice_id
    )
    session.add(progress)
    char.current_node_id = node.id

    await session.commit()
    await session.refresh(char)
    await session.refresh(log)

    # 9. Формируем ответ
    levels = get_character_levels(char)
    today_stats = get_today_stats(char, log, today)

    return {
        "node_id": node.id,
        "choice_id": req.choice_id,
        "applied_effects": applied_effects,
        "character": {
            "current_node_id": char.current_node_id,
            "distance_walked_m": float(char.distance_walked_m),
            "levels": levels,
            "xp": {"endurance": char.endurance_xp, "strength": char.strength_xp, "intellect": char.intellect_xp}
        },
        "today": today_stats
    }