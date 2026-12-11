from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from datetime import date

from app.database import get_session
from app.models.character import Character
from app.models.daily_log import DailyLog
from app.schemas.log import DailyLogCreate, DailyLogResponse
from app.routers.characters import get_current_user
from app.models.user import User
from app.services.logs import apply_daily_log
from app.services.progression import get_character_levels, get_today_stats

router = APIRouter(prefix="/logs", tags=["logs"])

@router.post("", response_model=DailyLogResponse)
async def create_or_update_log(
    data: DailyLogCreate,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
):
    # 1. Ищем персонажа
    res = await session.execute(select(Character).where(Character.user_id == user.id))
    char = res.scalars().first()
    if not char:
        raise HTTPException(status_code=404, detail="Character not found")

    today = date.today()
    
    # 2. Ищем лог за сегодня
    log_res = await session.execute(
        select(DailyLog).where(DailyLog.character_id == char.id, DailyLog.log_date == today)
    )
    log = log_res.scalars().first()
    
    # Запрещаем перезаписывать лог за сегодня (можно вносить данные только 1 раз в день)
    if log:
        raise HTTPException(status_code=400, detail="Вы уже вносили данные сегодня. Возвращайтесь завтра!")
    
    # Создаем новый лог
    log = DailyLog(character_id=char.id, log_date=today)
    session.add(log)
    
    # 3. Если клиент прислал режим силы, обновляем его в профиле персонажа
    if data.strength_mode:
        char.strength_mode = data.strength_mode
    
    # 4. Применяем логику начисления XP
    # Передаем словарь данных (model_dump) в наш сервис
    gained_xp = apply_daily_log(char, log, data.model_dump())
    
    await session.commit()
    await session.refresh(char)
    await session.refresh(log)
    
    # 5. Формируем ответ
    levels = get_character_levels(char)
    today_stats = get_today_stats(char, log, today)
    
    return DailyLogResponse(
        log_date=today,
        gained_xp=gained_xp,
        levels=levels,
        today=today_stats
    )