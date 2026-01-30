# Конфигурация бота "Дела судебные"
import os

# Telegram Bot Token
BOT_TOKEN = os.environ.get("BOT_TOKEN")

# Groq API (LLaMA)
GROK_API_KEY = os.environ.get("GROK_API_KEY")
GROK_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROK_MODEL = "llama-3.3-70b-versatile"

# База данных
DATABASE_PATH = "game.db"

# Настройки игры
GAME_SETTINGS = {
    "starting_reputation": 50,
    "max_reputation": 100,
    "min_reputation": 0,
    "reputation_per_correct": 5,
    "reputation_per_wrong": -10,
    "cases_for_promotion": 10,
}

# Уровни карьеры
CAREER_LEVELS = [
    {"name": "Мировой судья", "min_cases": 0, "difficulty": 1},
    {"name": "Судья районного суда", "min_cases": 10, "difficulty": 2},
    {"name": "Судья областного суда", "min_cases": 30, "difficulty": 3},
    {"name": "Судья Верховного суда", "min_cases": 60, "difficulty": 4},
    {"name": "Председатель Верховного суда", "min_cases": 100, "difficulty": 5},
]
