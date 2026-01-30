"""
Модели базы данных для игры "Дела судебные"
"""
import aiosqlite
from config import DATABASE_PATH, GAME_SETTINGS


async def init_db():
    """Инициализация базы данных"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        # Таблица игроков
        await db.execute("""
            CREATE TABLE IF NOT EXISTS players (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                reputation INTEGER DEFAULT 50,
                career_level INTEGER DEFAULT 0,
                total_cases INTEGER DEFAULT 0,
                correct_decisions INTEGER DEFAULT 0,
                wrong_decisions INTEGER DEFAULT 0,
                current_mode TEXT DEFAULT NULL,
                tutorial_completed INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Таблица истории дел
        await db.execute("""
            CREATE TABLE IF NOT EXISTS case_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                case_type TEXT,
                case_summary TEXT,
                player_decision TEXT,
                correct_decision TEXT,
                was_correct INTEGER,
                reputation_change INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES players (user_id)
            )
        """)
        
        await db.commit()


async def get_player(user_id: int) -> dict | None:
    """Получить данные игрока"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT * FROM players WHERE user_id = ?", (user_id,)
        )
        row = await cursor.fetchone()
        return dict(row) if row else None


async def create_player(user_id: int, username: str = None, first_name: str = None) -> dict:
    """Создать нового игрока"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute(
            """INSERT INTO players (user_id, username, first_name, reputation) 
               VALUES (?, ?, ?, ?)""",
            (user_id, username, first_name, GAME_SETTINGS["starting_reputation"])
        )
        await db.commit()
    return await get_player(user_id)


async def get_or_create_player(user_id: int, username: str = None, first_name: str = None) -> dict:
    """Получить или создать игрока"""
    player = await get_player(user_id)
    if not player:
        player = await create_player(user_id, username, first_name)
    return player


async def update_player(user_id: int, **kwargs):
    """Обновить данные игрока"""
    if not kwargs:
        return
    
    fields = ", ".join(f"{k} = ?" for k in kwargs.keys())
    values = list(kwargs.values()) + [user_id]
    
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute(
            f"UPDATE players SET {fields} WHERE user_id = ?",
            values
        )
        await db.commit()


async def update_after_decision(user_id: int, was_correct: bool, reputation_change: int):
    """Обновить статистику после решения"""
    player = await get_player(user_id)
    if not player:
        return
    
    new_reputation = max(
        GAME_SETTINGS["min_reputation"],
        min(GAME_SETTINGS["max_reputation"], player["reputation"] + reputation_change)
    )
    
    updates = {
        "reputation": new_reputation,
        "total_cases": player["total_cases"] + 1,
    }
    
    if was_correct:
        updates["correct_decisions"] = player["correct_decisions"] + 1
    else:
        updates["wrong_decisions"] = player["wrong_decisions"] + 1
    
    await update_player(user_id, **updates)


async def save_case_history(
    user_id: int,
    case_type: str,
    case_summary: str,
    player_decision: str,
    correct_decision: str,
    was_correct: bool,
    reputation_change: int
):
    """Сохранить дело в историю"""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute(
            """INSERT INTO case_history 
               (user_id, case_type, case_summary, player_decision, correct_decision, was_correct, reputation_change)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (user_id, case_type, case_summary, player_decision, correct_decision, was_correct, reputation_change)
        )
        await db.commit()


async def get_player_stats(user_id: int) -> dict:
    """Получить статистику игрока"""
    player = await get_player(user_id)
    if not player:
        return None
    
    total = player["total_cases"]
    correct = player["correct_decisions"]
    
    return {
        "total_cases": total,
        "correct_decisions": correct,
        "wrong_decisions": player["wrong_decisions"],
        "accuracy": round(correct / total * 100, 1) if total > 0 else 0,
        "reputation": player["reputation"],
        "career_level": player["career_level"],
    }
