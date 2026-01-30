"""
Игровой движок - управление состоянием и этапами дела
"""
from dataclasses import dataclass, field
from typing import Optional
from enum import Enum


class CaseStage(Enum):
    """Этапы рассмотрения дела"""
    START = "start"              # Начало дела
    PLAINTIFF = "plaintiff"      # Выступление истца
    DEFENDANT = "defendant"      # Выступление ответчика
    LAWYER = "lawyer"            # Речь адвоката
    WITNESS = "witness"          # Показания свидетеля
    EVIDENCE = "evidence"        # Изучение улик
    DECISION = "decision"        # Вынесение решения
    RESULT = "result"            # Результат


class GameMode(Enum):
    """Режимы игры"""
    TUTORIAL = "tutorial"        # Обучение
    ENDLESS = "endless"          # Бесконечные дела
    CAREER = "career"            # Карьера


@dataclass
class GameState:
    """Состояние игры для конкретного пользователя"""
    user_id: int
    mode: Optional[GameMode] = None
    current_case: Optional[dict] = None
    current_stage: CaseStage = CaseStage.START
    case_number: int = 0
    
    def reset(self):
        """Сбросить текущую игру"""
        self.current_case = None
        self.current_stage = CaseStage.START
    
    def next_stage(self) -> CaseStage:
        """Переход к следующему этапу"""
        stages = [
            CaseStage.START,
            CaseStage.PLAINTIFF,
            CaseStage.DEFENDANT,
            CaseStage.LAWYER,
            CaseStage.WITNESS,
            CaseStage.EVIDENCE,
            CaseStage.DECISION,
            CaseStage.RESULT
        ]
        
        current_index = stages.index(self.current_stage)
        
        # Пропускаем этапы если нет данных
        while current_index < len(stages) - 1:
            current_index += 1
            next_stage = stages[current_index]
            
            # Проверяем есть ли данные для этапа
            if next_stage == CaseStage.LAWYER:
                if not self.current_case.get("lawyer_speech"):
                    continue
            elif next_stage == CaseStage.WITNESS:
                if not self.current_case.get("witness"):
                    continue
            elif next_stage == CaseStage.EVIDENCE:
                if not self.current_case.get("evidence"):
                    continue
            
            self.current_stage = next_stage
            break
        
        return self.current_stage


# Хранилище состояний игроков (в памяти)
_game_states: dict[int, GameState] = {}


def get_game_state(user_id: int) -> GameState:
    """Получить состояние игры для пользователя"""
    if user_id not in _game_states:
        _game_states[user_id] = GameState(user_id=user_id)
    return _game_states[user_id]


def reset_game_state(user_id: int):
    """Сбросить состояние игры"""
    if user_id in _game_states:
        _game_states[user_id].reset()


def check_decision(case: dict, decision_id: str) -> tuple[bool, str, str]:
    """
    Проверить решение игрока
    Возвращает: (правильно?, объяснение, правильный ответ)
    """
    correct_decision = None
    player_decision = None
    
    for decision in case.get("decisions", []):
        if decision["id"] == decision_id:
            player_decision = decision
        if decision.get("is_correct"):
            correct_decision = decision
    
    if not player_decision or not correct_decision:
        return False, "Ошибка при проверке решения", ""
    
    is_correct = player_decision.get("is_correct", False)
    explanation = player_decision.get("explanation", "")
    correct_text = correct_decision.get("text", "")
    
    return is_correct, explanation, correct_text
