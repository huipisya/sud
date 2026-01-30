"""
Клавиатуры для Telegram бота
"""
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton


def get_main_menu_keyboard() -> InlineKeyboardMarkup:
    """Главное меню"""
    buttons = [
        [InlineKeyboardButton(text="📚 Обучение", callback_data="mode_tutorial")],
        [InlineKeyboardButton(text="♾️ Бесконечные дела", callback_data="mode_endless")],
        [InlineKeyboardButton(text="📈 Карьера судьи", callback_data="mode_career")],
        [InlineKeyboardButton(text="📊 Статистика", callback_data="stats")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_start_case_keyboard() -> InlineKeyboardMarkup:
    """Кнопка начала дела"""
    buttons = [
        [InlineKeyboardButton(text="📖 Начать рассмотрение", callback_data="case_start")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_next_stage_keyboard(stage: str, label: str = None) -> InlineKeyboardMarkup:
    """Кнопка перехода к следующему этапу"""
    labels = {
        "plaintiff": "🎙️ Заслушать истца",
        "defendant": "🎙️ Заслушать ответчика",
        "lawyer": "👨‍⚖️ Заслушать адвоката",
        "witness": "👁️ Заслушать свидетеля",
        "evidence": "📎 Изучить улики",
        "decision": "⚖️ Вынести решение",
    }
    
    text = label or labels.get(stage, "➡️ Далее")
    
    buttons = [
        [InlineKeyboardButton(text=text, callback_data=f"stage_{stage}")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_decisions_keyboard(decisions: list) -> InlineKeyboardMarkup:
    """Клавиатура с вариантами решения"""
    buttons = []
    
    emojis = ["1️⃣", "2️⃣", "3️⃣", "4️⃣"]
    
    for i, decision in enumerate(decisions):
        emoji = emojis[i] if i < len(emojis) else "➡️"
        buttons.append([
            InlineKeyboardButton(
                text=f"{emoji} {decision['text'][:50]}{'...' if len(decision['text']) > 50 else ''}",
                callback_data=f"decide_{decision['id']}"
            )
        ])
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_after_result_keyboard() -> InlineKeyboardMarkup:
    """Кнопки после результата"""
    buttons = [
        [InlineKeyboardButton(text="📋 Следующее дело", callback_data="next_case")],
        [InlineKeyboardButton(text="🏠 В меню", callback_data="main_menu")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_back_to_menu_keyboard() -> InlineKeyboardMarkup:
    """Кнопка возврата в меню"""
    buttons = [
        [InlineKeyboardButton(text="🏠 В меню", callback_data="main_menu")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)
