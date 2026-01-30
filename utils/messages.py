"""
Шаблоны сообщений для игры
"""
from config import CAREER_LEVELS


def get_welcome_message(first_name: str) -> str:
    """Приветственное сообщение"""
    return f"""⚖️ <b>ДЕЛА СУДЕБНЫЕ</b>

Добро пожаловать, <b>{first_name}</b>!

Вы назначены судьёй. Ваша задача — вершить правосудие, выслушивая стороны и вынося справедливые решения.

<b>Режимы игры:</b>
📚 <b>Обучение</b> — первое дело для знакомства с механикой
♾️ <b>Бесконечные дела</b> — практика без последствий
📈 <b>Карьера</b> — от мирового судьи до Верховного суда

Выберите режим:"""


def get_case_intro_message(case: dict) -> str:
    """Начало дела"""
    emoji = case.get("_emoji", "📋")
    return f"""{emoji} <b>ДЕЛО {case['case_number']}</b>

<b>{case['case_type']}</b>

{case['description']}"""


def get_plaintiff_message(case: dict) -> str:
    """Сообщение истца/потерпевшего"""
    plaintiff = case["plaintiff"]
    role_emoji = "👩" if "а " in plaintiff["name"][-3:] else "👨"
    
    return f"""{role_emoji} <b>{plaintiff['role'].upper()}</b> — {plaintiff['name']}:

<i>"{plaintiff['speech']}"</i>"""


def get_defendant_message(case: dict) -> str:
    """Сообщение ответчика"""
    defendant = case["defendant"]
    role_emoji = "👩" if "а " in defendant["name"][-3:] else "👨"
    
    return f"""{role_emoji} <b>{defendant['role'].upper()}</b> — {defendant['name']}:

<i>"{defendant['speech']}"</i>"""


def get_lawyer_message(case: dict) -> str:
    """Сообщение адвоката"""
    if not case.get("lawyer_speech"):
        return None
    
    return f"""👨‍⚖️ <b>АДВОКАТ ЗАЩИТЫ</b>:

<i>"{case['lawyer_speech']}"</i>"""


def get_witness_message(case: dict) -> str:
    """Сообщение свидетеля"""
    witness = case.get("witness")
    if not witness:
        return None
    
    return f"""👁️ <b>СВИДЕТЕЛЬ</b> — {witness['name']}:

<i>"{witness['speech']}"</i>"""


def get_evidence_message(case: dict) -> str:
    """Список улик"""
    evidence = case.get("evidence", [])
    if not evidence:
        return None
    
    evidence_list = "\n".join(f"• {e}" for e in evidence)
    
    return f"""📎 <b>МАТЕРИАЛЫ ДЕЛА:</b>

{evidence_list}"""


def get_decision_prompt_message() -> str:
    """Запрос решения"""
    return """⚖️ <b>ВАШЕ РЕШЕНИЕ</b>

Выслушав стороны и изучив материалы дела, 
какое решение вы выносите?"""


def get_result_message(is_correct: bool, explanation: str, correct_answer: str, reputation_change: int) -> str:
    """Результат решения"""
    if is_correct:
        emoji = "✅"
        title = "ВЕРНОЕ РЕШЕНИЕ!"
        rep_text = f"+{reputation_change} к репутации"
    else:
        emoji = "❌"
        title = "НЕВЕРНОЕ РЕШЕНИЕ"
        rep_text = f"{reputation_change} к репутации"
    
    result = f"""{emoji} <b>{title}</b>

{explanation}"""
    
    if not is_correct:
        result += f"\n\n<b>Правильный ответ:</b> {correct_answer}"
    
    result += f"\n\n<b>Репутация:</b> {rep_text}"
    
    return result


def get_stats_message(stats: dict, player: dict) -> str:
    """Сообщение со статистикой"""
    level = CAREER_LEVELS[player.get("career_level", 0)]
    
    # Прогресс-бар репутации
    rep = stats["reputation"]
    progress = "█" * (rep // 10) + "░" * (10 - rep // 10)
    
    return f"""📊 <b>СТАТИСТИКА</b>

👤 <b>Должность:</b> {level['name']}
⭐ <b>Репутация:</b> [{progress}] {rep}/100

📋 <b>Всего дел:</b> {stats['total_cases']}
✅ <b>Верных решений:</b> {stats['correct_decisions']}
❌ <b>Ошибок:</b> {stats['wrong_decisions']}
🎯 <b>Точность:</b> {stats['accuracy']}%"""


def get_career_level_up_message(new_level: int) -> str:
    """Сообщение о повышении"""
    level = CAREER_LEVELS[new_level]
    return f"""🎉 <b>ПОВЫШЕНИЕ!</b>

Вы назначены на должность:
<b>{level['name']}</b>

Теперь вам будут поступать более сложные дела."""


def get_game_over_message() -> str:
    """Сообщение об увольнении"""
    return """💔 <b>УВОЛЬНЕНИЕ</b>

Ваша репутация упала до критического уровня.
Вы отстранены от должности судьи.

Но не отчаивайтесь! Начните карьеру заново."""
