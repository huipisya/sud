"""
Обработчики для Telegram бота "Дела судебные"
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, FSInputFile
from aiogram.filters import Command
import os

from database.models import (
    get_or_create_player, 
    get_player, 
    update_player, 
    update_after_decision,
    save_case_history,
    get_player_stats
)
from game.engine import (
    get_game_state, 
    reset_game_state, 
    GameMode, 
    CaseStage,
    check_decision
)
from game.case_generator import generate_case, TUTORIAL_CASE
from utils.keyboards import (
    get_main_menu_keyboard,
    get_start_case_keyboard,
    get_next_stage_keyboard,
    get_decisions_keyboard,
    get_after_result_keyboard,
    get_back_to_menu_keyboard
)
from utils.messages import (
    get_welcome_message,
    get_case_intro_message,
    get_plaintiff_message,
    get_defendant_message,
    get_lawyer_message,
    get_witness_message,
    get_evidence_message,
    get_decision_prompt_message,
    get_result_message,
    get_stats_message,
    get_career_level_up_message,
    get_game_over_message
)
from config import GAME_SETTINGS, CAREER_LEVELS


router = Router()

# Путь к ассетам (временно из папки brain, потом можно перенести в assets)
ASSETS_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")
BRAIN_PATH = r"C:\Users\kiril\.gemini\antigravity\brain\7f81186b-7708-4d1c-aca2-1aba7f49d6d8"

# Маппинг имён картинок к сгенерированным файлам
IMAGE_MAP = {
    "courtroom.png": "courtroom_1769341342022.png",
    "judge.png": "judge_1769341355155.png",
    "plaintiff.png": "plaintiff_1769341370677.png",
    "defendant.png": "defendant_1769341386573.png",
    "witness.png": "witness_1769341403033.png",
}


async def send_with_image(message_or_callback, text: str, keyboard=None, image_name: str = None):
    """Отправить сообщение с картинкой если есть"""
    if isinstance(message_or_callback, CallbackQuery):
        chat_id = message_or_callback.message.chat.id
        bot = message_or_callback.bot
    else:
        chat_id = message_or_callback.chat.id
        bot = message_or_callback.bot
    
    # Проверяем есть ли картинка
    if image_name:
        # Сначала ищем в assets
        image_path = os.path.join(ASSETS_PATH, "images", image_name)
        
        # Если нет в assets, ищем в brain через маппинг
        if not os.path.exists(image_path) and image_name in IMAGE_MAP:
            image_path = os.path.join(BRAIN_PATH, IMAGE_MAP[image_name])
        
        if os.path.exists(image_path):
            photo = FSInputFile(image_path)
            await bot.send_photo(
                chat_id=chat_id,
                photo=photo,
                caption=text,
                reply_markup=keyboard,
                parse_mode="HTML"
            )
            return
    
    # Если нет картинки - просто текст
    await bot.send_message(
        chat_id=chat_id,
        text=text,
        reply_markup=keyboard,
        parse_mode="HTML"
    )


async def send_gif(callback: CallbackQuery, gif_name: str):
    """Отправить GIF"""
    gif_path = os.path.join(ASSETS_PATH, "gifs", gif_name)
    if os.path.exists(gif_path):
        animation = FSInputFile(gif_path)
        await callback.bot.send_animation(
            chat_id=callback.message.chat.id,
            animation=animation
        )


# === КОМАНДА /start ===

@router.message(Command("start"))
async def cmd_start(message: Message):
    """Обработка команды /start"""
    user = message.from_user
    
    # Создаём или получаем игрока
    await get_or_create_player(
        user_id=user.id,
        username=user.username,
        first_name=user.first_name
    )
    
    # Сбрасываем состояние игры
    reset_game_state(user.id)
    
    # Отправляем приветствие
    await send_with_image(
        message,
        get_welcome_message(user.first_name or "Судья"),
        get_main_menu_keyboard(),
        "judge.png"
    )


# === ГЛАВНОЕ МЕНЮ ===

@router.callback_query(F.data == "main_menu")
async def show_main_menu(callback: CallbackQuery):
    """Показать главное меню"""
    user = callback.from_user
    reset_game_state(user.id)
    
    await callback.message.edit_text(
        get_welcome_message(user.first_name or "Судья"),
        reply_markup=get_main_menu_keyboard(),
        parse_mode="HTML"
    )
    await callback.answer()


# === ВЫБОР РЕЖИМА ===

@router.callback_query(F.data.startswith("mode_"))
async def select_mode(callback: CallbackQuery):
    """Выбор режима игры"""
    mode_name = callback.data.replace("mode_", "")
    user_id = callback.from_user.id
    
    state = get_game_state(user_id)
    
    if mode_name == "tutorial":
        state.mode = GameMode.TUTORIAL
        state.current_case = TUTORIAL_CASE.copy()
    elif mode_name == "endless":
        state.mode = GameMode.ENDLESS
        state.current_case = await generate_case(difficulty=2)
    elif mode_name == "career":
        state.mode = GameMode.CAREER
        player = await get_player(user_id)
        level = player.get("career_level", 0) if player else 0
        difficulty = CAREER_LEVELS[level]["difficulty"]
        state.current_case = await generate_case(difficulty=difficulty)
    
    # Проверяем, удалось ли сгенерировать дело
    if state.current_case is None:
        await callback.message.edit_text(
            "⚖️ <b>СУД ВРЕМЕННО ЗАКРЫТ</b>\n\n"
            "🏖️ Извините, судья ушёл в отпуск!\n\n"
            "Но не переживайте — он скоро вернётся и продолжит вершить правосудие.\n\n"
            "<i>Попробуйте ещё раз через минуту...</i>",
            reply_markup=get_back_to_menu_keyboard(),
            parse_mode="HTML"
        )
        await callback.answer()
        return
    
    state.current_stage = CaseStage.START
    
    # Отправляем начало дела
    await send_with_image(
        callback,
        get_case_intro_message(state.current_case),
        get_next_stage_keyboard("plaintiff"),
        "courtroom.png"
    )
    await callback.answer()


# === ЭТАПЫ ДЕЛА ===

@router.callback_query(F.data == "stage_plaintiff")
async def stage_plaintiff(callback: CallbackQuery):
    """Этап: истец"""
    state = get_game_state(callback.from_user.id)
    state.current_stage = CaseStage.PLAINTIFF
    
    await send_with_image(
        callback,
        get_plaintiff_message(state.current_case),
        get_next_stage_keyboard("defendant"),
        "plaintiff.png"
    )
    await callback.answer()


@router.callback_query(F.data == "stage_defendant")
async def stage_defendant(callback: CallbackQuery):
    """Этап: ответчик"""
    state = get_game_state(callback.from_user.id)
    state.current_stage = CaseStage.DEFENDANT
    
    # Определяем следующий этап
    case = state.current_case
    if case.get("lawyer_speech"):
        next_stage = "lawyer"
    elif case.get("witness"):
        next_stage = "witness"
    elif case.get("evidence"):
        next_stage = "evidence"
    else:
        next_stage = "decision"
    
    await send_with_image(
        callback,
        get_defendant_message(state.current_case),
        get_next_stage_keyboard(next_stage),
        "defendant.png"
    )
    await callback.answer()


@router.callback_query(F.data == "stage_lawyer")
async def stage_lawyer(callback: CallbackQuery):
    """Этап: адвокат"""
    state = get_game_state(callback.from_user.id)
    state.current_stage = CaseStage.LAWYER
    
    case = state.current_case
    text = get_lawyer_message(case)
    
    if case.get("witness"):
        next_stage = "witness"
    elif case.get("evidence"):
        next_stage = "evidence"
    else:
        next_stage = "decision"
    
    await send_with_image(
        callback,
        text,
        get_next_stage_keyboard(next_stage)
    )
    await callback.answer()


@router.callback_query(F.data == "stage_witness")
async def stage_witness(callback: CallbackQuery):
    """Этап: свидетель"""
    state = get_game_state(callback.from_user.id)
    state.current_stage = CaseStage.WITNESS
    
    case = state.current_case
    text = get_witness_message(case)
    
    if case.get("evidence"):
        next_stage = "evidence"
    else:
        next_stage = "decision"
    
    await send_with_image(
        callback,
        text,
        get_next_stage_keyboard(next_stage),
        "witness.png"
    )
    await callback.answer()


@router.callback_query(F.data == "stage_evidence")
async def stage_evidence(callback: CallbackQuery):
    """Этап: улики"""
    state = get_game_state(callback.from_user.id)
    state.current_stage = CaseStage.EVIDENCE
    
    text = get_evidence_message(state.current_case)
    
    await send_with_image(
        callback,
        text,
        get_next_stage_keyboard("decision")
    )
    await callback.answer()


@router.callback_query(F.data == "stage_decision")
async def stage_decision(callback: CallbackQuery):
    """Этап: решение"""
    state = get_game_state(callback.from_user.id)
    state.current_stage = CaseStage.DECISION
    
    decisions = state.current_case.get("decisions", [])
    
    await send_with_image(
        callback,
        get_decision_prompt_message(),
        get_decisions_keyboard(decisions)
    )
    await callback.answer()


# === РЕШЕНИЕ ===

@router.callback_query(F.data.startswith("decide_"))
async def make_decision(callback: CallbackQuery):
    """Обработка решения игрока"""
    decision_id = callback.data.replace("decide_", "")
    user_id = callback.from_user.id
    
    state = get_game_state(user_id)
    case = state.current_case
    
    # Проверяем решение
    is_correct, explanation, correct_answer = check_decision(case, decision_id)
    
    # Вычисляем изменение репутации
    if is_correct:
        reputation_change = GAME_SETTINGS["reputation_per_correct"]
    else:
        reputation_change = GAME_SETTINGS["reputation_per_wrong"]
    
    # Обновляем статистику (кроме обучения)
    if state.mode != GameMode.TUTORIAL:
        await update_after_decision(user_id, is_correct, reputation_change)
        
        # Сохраняем дело в историю
        player_decision = next(
            (d["text"] for d in case["decisions"] if d["id"] == decision_id), 
            ""
        )
        await save_case_history(
            user_id=user_id,
            case_type=case.get("_type", "unknown"),
            case_summary=case.get("title", ""),
            player_decision=player_decision,
            correct_decision=correct_answer,
            was_correct=is_correct,
            reputation_change=reputation_change
        )
        
        # Проверяем повышение в карьере
        if state.mode == GameMode.CAREER:
            player = await get_player(user_id)
            current_level = player.get("career_level", 0)
            total_cases = player.get("total_cases", 0)
            reputation = player.get("reputation", 50)
            
            # Проверка на увольнение
            if reputation <= 0:
                await callback.message.edit_text(
                    get_game_over_message(),
                    reply_markup=get_back_to_menu_keyboard(),
                    parse_mode="HTML"
                )
                # Сбрасываем карьеру
                await update_player(user_id, career_level=0, reputation=50)
                await callback.answer()
                return
            
            # Проверка на повышение
            if current_level < len(CAREER_LEVELS) - 1:
                next_level = CAREER_LEVELS[current_level + 1]
                if total_cases >= next_level["min_cases"]:
                    await update_player(user_id, career_level=current_level + 1)
                    # Отправляем сообщение о повышении
                    await callback.bot.send_message(
                        chat_id=callback.message.chat.id,
                        text=get_career_level_up_message(current_level + 1),
                        parse_mode="HTML"
                    )
    
    # Отправляем GIF молотка
    await send_gif(callback, "gavel.gif")
    
    # Отправляем результат
    result_text = get_result_message(is_correct, explanation, correct_answer, reputation_change)
    
    await callback.bot.send_message(
        chat_id=callback.message.chat.id,
        text=result_text,
        reply_markup=get_after_result_keyboard(),
        parse_mode="HTML"
    )
    
    # Для обучения помечаем как пройденное
    if state.mode == GameMode.TUTORIAL:
        await update_player(user_id, tutorial_completed=1)
    
    state.current_stage = CaseStage.RESULT
    await callback.answer()


# === СЛЕДУЮЩЕЕ ДЕЛО ===

@router.callback_query(F.data == "next_case")
async def next_case(callback: CallbackQuery):
    """Следующее дело"""
    user_id = callback.from_user.id
    state = get_game_state(user_id)
    
    # Генерируем новое дело
    if state.mode == GameMode.CAREER:
        player = await get_player(user_id)
        level = player.get("career_level", 0) if player else 0
        difficulty = CAREER_LEVELS[level]["difficulty"]
        state.current_case = await generate_case(difficulty=difficulty)
    else:
        state.current_case = await generate_case(difficulty=2)
    
    # Проверяем, удалось ли сгенерировать дело
    if state.current_case is None:
        await callback.bot.send_message(
            chat_id=callback.message.chat.id,
            text="⚖️ <b>СУД ВРЕМЕННО ЗАКРЫТ</b>\n\n"
                 "🏖️ Извините, судья ушёл в отпуск!\n\n"
                 "Но не переживайте — он скоро вернётся и продолжит вершить правосудие.\n\n"
                 "<i>Попробуйте ещё раз через минуту...</i>",
            reply_markup=get_back_to_menu_keyboard(),
            parse_mode="HTML"
        )
        await callback.answer()
        return
    
    state.current_stage = CaseStage.START
    state.case_number += 1
    
    # Отправляем начало дела
    await send_with_image(
        callback,
        get_case_intro_message(state.current_case),
        get_next_stage_keyboard("plaintiff"),
        "courtroom.png"
    )
    await callback.answer()


# === СТАТИСТИКА ===

@router.callback_query(F.data == "stats")
async def show_stats(callback: CallbackQuery):
    """Показать статистику"""
    user_id = callback.from_user.id
    
    stats = await get_player_stats(user_id)
    player = await get_player(user_id)
    
    if not stats or not player:
        await callback.message.edit_text(
            "📊 <b>СТАТИСТИКА</b>\n\nВы ещё не рассмотрели ни одного дела!",
            reply_markup=get_back_to_menu_keyboard(),
            parse_mode="HTML"
        )
    else:
        await callback.message.edit_text(
            get_stats_message(stats, player),
            reply_markup=get_back_to_menu_keyboard(),
            parse_mode="HTML"
        )
    
    await callback.answer()
