"""
Генератор судебных дел через Grok API
"""
import aiohttp
import json
import random
from config import GROK_API_KEY, GROK_API_URL, GROK_MODEL


# Типы дел
CASE_TYPES = {
    "civil": {
        "name": "Гражданское дело",
        "emoji": "📋",
        "examples": [
            "раздел имущества при разводе",
            "взыскание долга",
            "защита прав потребителей",
            "возмещение ущерба от ДТП",
            "спор о наследстве",
            "незаконное увольнение",
            "нарушение авторских прав",
        ]
    },
    "administrative": {
        "name": "Административное дело",
        "emoji": "🚗",
        "examples": [
            "превышение скорости",
            "парковка в неположенном месте",
            "мелкое хулиганство",
            "нарушение тишины",
            "незаконная торговля",
        ]
    },
    "criminal": {
        "name": "Уголовное дело",
        "emoji": "⚖️",
        "examples": [
            "кража в магазине",
            "мошенничество",
            "причинение вреда здоровью",
            "угроза убийством",
            "вымогательство",
            "взятка",
        ]
    }
}


CASE_PROMPT = """Ты — генератор судебных дел для игры. Создай реалистичное судебное дело.

ТИП ДЕЛА: {case_type}
ТЕМА: {topic}
СЛОЖНОСТЬ: {difficulty}/5

Сгенерируй дело в формате JSON:
{{
    "case_number": "номер дела (формат: XX-YYYY/АД)",
    "case_type": "{case_type_name}",
    "title": "краткое название дела",
    "description": "официальное описание дела (2-3 предложения, судебным стилем)",
    
    "plaintiff": {{
        "name": "ФИО истца/потерпевшего",
        "role": "истец/потерпевший/прокурор",
        "speech": "эмоциональная речь от первого лица с аргументами (3-5 предложений, разговорный стиль)"
    }},
    
    "defendant": {{
        "name": "ФИО ответчика/обвиняемого", 
        "role": "ответчик/обвиняемый",
        "speech": "защитная речь от первого лица (3-5 предложений, разговорный стиль)",
        "has_lawyer": true/false
    }},
    
    "lawyer_speech": "речь адвоката если есть (2-3 предложения, юридический стиль)" или null,
    
    "witness": {{
        "name": "ФИО свидетеля",
        "speech": "показания свидетеля (2-3 предложения)"
    }} или null,
    
    "evidence": ["улика 1", "улика 2"],
    
    "decisions": [
        {{
            "id": "a",
            "text": "первый вариант решения",
            "is_correct": true/false,
            "explanation": "почему это решение правильное/неправильное"
        }},
        {{
            "id": "b",
            "text": "второй вариант решения",
            "is_correct": true/false,
            "explanation": "почему это решение правильное/неправильное"
        }},
        {{
            "id": "c",
            "text": "третий вариант решения",
            "is_correct": true/false,
            "explanation": "почему это решение правильное/неправильное"
        }}
    ]
}}

ВАЖНО:
- Только один вариант решения должен быть правильным (is_correct: true)
- Речи сторон должны быть эмоциональными и живыми
- Решения должны быть неочевидными, требующими анализа
- Используй русские имена и реалии
- КРИТИЧНО: текст каждого решения (поле "text") должен быть ОЧЕНЬ КОРОТКИМ — максимум 40 символов! Например: "Оправдать ответчика", "Штраф 50 000 ₽", "Назначить экспертизу"

Верни ТОЛЬКО JSON, без markdown и пояснений."""


async def generate_case(difficulty: int = 1, case_type: str = None) -> dict:
    """Генерация судебного дела через Grok API"""
    
    # Выбор типа дела
    if case_type is None:
        case_type = random.choice(list(CASE_TYPES.keys()))
    
    case_info = CASE_TYPES[case_type]
    topic = random.choice(case_info["examples"])
    
    prompt = CASE_PROMPT.format(
        case_type=case_type,
        case_type_name=case_info["name"],
        topic=topic,
        difficulty=difficulty
    )
    
    try:
        async with aiohttp.ClientSession() as session:
            headers = {
                "Authorization": f"Bearer {GROK_API_KEY}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": GROK_MODEL,
                "messages": [
                    {"role": "system", "content": "Ты генератор судебных дел для игры. Отвечай только валидным JSON."},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.8,
                "max_tokens": 2000
            }
            
            async with session.post(GROK_API_URL, headers=headers, json=payload) as response:
                if response.status != 200:
                    error_text = await response.text()
                    print(f"Grok API error: {response.status} - {error_text}")
                    return None
                
                data = await response.json()
                content = data["choices"][0]["message"]["content"]
                
                # Очистка от возможного markdown
                content = content.strip()
                if content.startswith("```"):
                    content = content.split("\n", 1)[1]
                if content.endswith("```"):
                    content = content.rsplit("```", 1)[0]
                content = content.strip()
                
                case = json.loads(content)
                case["_type"] = case_type
                case["_emoji"] = case_info["emoji"]
                return case
                
    except json.JSONDecodeError as e:
        print(f"JSON parse error: {e}")
        return None
    except Exception as e:
        print(f"Case generation error: {e}")
        return None


def get_fallback_case(case_type: str = "civil") -> dict:
    """Запасное дело если API недоступен"""
    case_info = CASE_TYPES.get(case_type, CASE_TYPES["civil"])
    
    return {
        "case_number": f"{random.randint(10,99)}-2026/ГД",
        "case_type": case_info["name"],
        "title": "Спор о возврате товара",
        "_type": case_type,
        "_emoji": case_info["emoji"],
        
        "description": "Рассматривается гражданское дело по иску Сидоровой А.П. к магазину 'ТехноМир' о возврате денежных средств за некачественный товар.",
        
        "plaintiff": {
            "name": "Сидорова Анна Петровна",
            "role": "истец",
            "speech": "Ваша честь! Я купила телевизор за 45 тысяч рублей, а через неделю он перестал включаться! Я пришла в магазин, а они говорят — сама сломала! Да я к нему даже не прикасалась толком! У меня чек есть, гарантия есть, а они отказываются возвращать деньги!"
        },
        
        "defendant": {
            "name": "Козлов Игорь Сергеевич",
            "role": "представитель ответчика",
            "speech": "Уважаемый суд, наша экспертиза показала механическое повреждение. Матрица разбита изнутри — это явно удар. Мы не можем отвечать за действия покупателя после продажи.",
            "has_lawyer": False
        },
        
        "lawyer_speech": None,
        
        "witness": {
            "name": "Петров Михаил Дмитриевич",
            "speech": "Я сосед истицы. Слышал, как курьер ронял коробку при доставке. Грохот был на весь подъезд."
        },
        
        "evidence": [
            "Чек о покупке от 15.01.2026",
            "Гарантийный талон",
            "Акт экспертизы магазина",
            "Показания свидетеля о падении при доставке"
        ],
        
        "decisions": [
            {
                "id": "a",
                "text": "Удовлетворить иск полностью — вернуть 45 000 ₽",
                "is_correct": True,
                "explanation": "Свидетель подтвердил повреждение при доставке. Магазин несёт ответственность за товар до момента передачи покупателю."
            },
            {
                "id": "b",
                "text": "Отказать в иске — повреждение по вине покупателя",
                "is_correct": False,
                "explanation": "Экспертиза магазина не является независимой, а показания свидетеля указывают на вину доставки."
            },
            {
                "id": "c",
                "text": "Назначить независимую экспертизу",
                "is_correct": False,
                "explanation": "Показаний свидетеля достаточно для установления факта повреждения при доставке."
            }
        ]
    }


# Обучающее дело (фиксированное)
TUTORIAL_CASE = {
    "case_number": "01-2026/ОБ",
    "case_type": "Обучающее дело",
    "title": "Дело о пропавшем пироге",
    "_type": "tutorial",
    "_emoji": "📚",
    
    "description": "Рассматривается шуточное дело для обучения механике игры. Бабушка Зинаида обвиняет соседского мальчика Васю в краже пирога с подоконника.",
    
    "plaintiff": {
        "name": "Кузнецова Зинаида Ивановна",
        "role": "потерпевшая",
        "speech": "Ваша честь! Этот хулиган украл мой пирог! Я поставила его на окно остывать, отвернулась на минуту — а пирога нет! И Васька этот рядом крутился, я видела!"
    },
    
    "defendant": {
        "name": "Смирнов Василий",
        "role": "обвиняемый",
        "speech": "Я не брал! Ну да, я там был, но я мимо проходил! Это, наверное, кот какой-нибудь! Или птицы! Я вообще пироги не люблю!",
        "has_lawyer": False
    },
    
    "lawyer_speech": None,
    
    "witness": {
        "name": "Сорокин Пётр Иванович",
        "speech": "Я сидел на лавочке и видел — большой рыжий кот запрыгнул на подоконник и утащил что-то. А мальчик просто мимо шёл."
    },
    
    "evidence": [
        "Пустая тарелка на подоконнике",
        "Рыжая шерсть на подоконнике",
        "Показания свидетеля"
    ],
    
    "decisions": [
        {
            "id": "a",
            "text": "Признать Васю виновным",
            "is_correct": False,
            "explanation": "Нет прямых доказательств вины. Свидетель указывает на кота."
        },
        {
            "id": "b",
            "text": "Оправдать Васю — недостаточно доказательств",
            "is_correct": True,
            "explanation": "Правильно! Свидетель видел кота, на подоконнике рыжая шерсть. Презумпция невиновности."
        },
        {
            "id": "c",
            "text": "Обязать Васю купить новый пирог",
            "is_correct": False,
            "explanation": "Нельзя наказывать без доказательств вины."
        }
    ]
}
