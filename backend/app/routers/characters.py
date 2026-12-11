from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from datetime import date

from app.database import get_session
from app.models.user import User
from app.models.character import Character
from app.models.daily_log import DailyLog
from app.schemas.character import CharacterCreate, CharacterResponse
from app.services.progression import get_character_levels, get_today_stats
from app import game_config as cfg

router = APIRouter(prefix="/characters", tags=["characters"])

from app.routers.auth import get_current_user

@router.post("", response_model=CharacterResponse, status_code=201)
async def create_character(
    data: CharacterCreate,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
):
    # Проверяем, нет ли уже персонажа
    result = await session.execute(select(Character).where(Character.user_id == user.id))
    char = result.scalars().first()
    
    if char:
        # Если есть, просто возвращаем его (идемпотентность)
        levels = get_character_levels(char)
        return CharacterResponse(
            id=char.id, name=char.name, strength_mode=char.strength_mode,
            levels=levels, xp={"endurance": char.endurance_xp, "strength": char.strength_xp, "intellect": char.intellect_xp},
            current_node_id=char.current_node_id, distance_walked_m=float(char.distance_walked_m),
            progress_percent=float(char.distance_walked_m) / cfg.TOTAL_MAP_DISTANCE_M * 100
        )
    
    # Создаем нового
    new_char = Character(
        user_id=user.id,
        name=data.name,
        strength_mode=data.strength_mode
    )
    session.add(new_char)
    await session.commit()
    await session.refresh(new_char)
    
    return CharacterResponse(
        id=new_char.id, name=new_char.name, strength_mode=new_char.strength_mode,
        levels={"endurance": 0, "strength": 0, "intellect": 0},
        xp={"endurance": 0, "strength": 0, "intellect": 0},
        current_node_id=None, distance_walked_m=0.0, progress_percent=0.0
    )

@router.get("/me", response_model=CharacterResponse)
async def get_my_character(
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
):
    result = await session.execute(select(Character).where(Character.user_id == user.id))
    char = result.scalars().first()
    
    if not char:
        raise HTTPException(status_code=404, detail="Character not found")
        
    today = date.today()
    log_result = await session.execute(
        select(DailyLog).where(DailyLog.character_id == char.id, DailyLog.log_date == today)
    )
    log = log_result.scalars().first()
    
    levels = get_character_levels(char)
    today_stats = get_today_stats(char, log, today)
    
    return CharacterResponse(
        id=char.id, name=char.name, strength_mode=char.strength_mode,
        levels=levels, xp={"endurance": char.endurance_xp, "strength": char.strength_xp, "intellect": char.intellect_xp},
        current_node_id=char.current_node_id, distance_walked_m=float(char.distance_walked_m),
        progress_percent=float(char.distance_walked_m) / cfg.TOTAL_MAP_DISTANCE_M * 100,
        today=today_stats
    )