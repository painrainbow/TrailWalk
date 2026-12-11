import asyncio
from app.database import SessionLocal
from app.models.map_node import MapNode

NODES = [
    {
        "id": 1, "position_m": 500, "type": "event", "title": "Разбойники на дороге",
        "description": "На пути встали трое с дубинами.",
        "payload": {
            "choices": [
                {"id": "fight", "label": "Победить силой", "requirement": {"stat": "strength", "min": 1}, 
                 "effects": [{"type": "endurance_xp", "value": 200}, {"type": "daily_limit_penalty_m", "value": -100}]},
                {"id": "talk", "label": "Уговорить интеллектом", "requirement": {"stat": "intellect", "min": 1}, 
                 "effects": []}
            ],
            "fallback": {"id": "flee", "label": "Убежать", "effects": [{"type": "halve_remaining_limit"}]}
        }
    },
    {
        "id": 2, "position_m": 1000, "type": "event", "title": "Старый мост",
        "description": "Мост шатается. Ветер сильный.",
        "payload": {
            "choices": [
                {"id": "cross", "label": "Перебежать", "requirement": {"stat": "endurance", "min": 2}, 
                 "effects": [{"type": "endurance_xp", "value": 300}]}
            ],
            "fallback": {"id": "walk_around", "label": "Обойти", "effects": [{"type": "daily_limit_penalty_m", "value": -100}]}
        }
    }
]

async def seed():
    async with SessionLocal() as session:
        for n in NODES:
            node = MapNode(**n)
            await session.merge(node) # Обновит, если уже есть
        await session.commit()
        print("Карта создана!")

if __name__ == "__main__":
    asyncio.run(seed())