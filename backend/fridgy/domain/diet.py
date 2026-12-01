"""Перевірка дієтичних обмежень за словами (страховка поверх AI).

AI отримує дієту як інструкцію, але може її порушити. Тому сервер ще й
перевіряє назву та інгредієнти рецепта за списками заборонених слів.

Важливо: слова зіставляються з ПОЧАТКОМ слова (а не з будь-яким підрядком),
щоб «риб» не спрацьовувало на «гриби», а «сир» на «сирий».
Це страховка, а не гарантія: невідомі слова вона не помітить.
"""
import re
from typing import Iterable

DIETS = ("none", "vegetarian", "vegan", "lactose_free")

# Початки слів (основи), які означають заборонений продукт.
_MEAT_STEMS = (
    "курк", "куря", "куряч", "індич", "індик", "качк", "качин", "гуск",
    "свин", "яловичи", "телят", "теляч", "баран", "кролик", "м'яс",
    "ковбас", "сосис", "шинк", "бекон", "сало", "печінк", "ребр",
    "філе", "стейк",
)
_MEAT_EXACT = ("фарш", "фаршу", "фаршем", "м'ясо")

_FISH_STEMS = (
    "риб", "лосос", "сьомг", "тунц", "оселед", "скумбр", "форел",
    "креветк", "кальмар", "краб", "мідії", "мідій", "тріск", "шпрот",
    "анчоус", "морепродукт", "минта", "хек",
)

_DAIRY_STEMS = (
    "молок", "молоч", "кисломолоч", "вершк", "сметан", "кефір", "йогурт",
    "масло", "масла", "маслом", "маслу", "сирн", "сирк", "моцарел", "пармезан", "фета", "маскарпоне",
    "рікот", "творог", "бринз", "ряжанк", "морозив", "згущ",
)
_DAIRY_EXACT = ("сир", "сиру", "сиром", "сири", "сирів", "сирові")

_EGG_STEMS = ("яйц", "яєчн", "яєць", "яйк", "омлет", "майонез", "желатин")
_EGG_EXACT = ("мед", "меду", "медом")

# Слова перед основою, які означають рослинний аналог (кокосове молоко тощо).
_PLANT_QUALIFIERS = (
    "кокосов", "мигдальн", "вівсян", "соєв", "рисов", "горіхов",
    "арахісов", "рослинн", "оливков", "соняшников", "кунжутн", "лляна",
)

_RULES = {
    "none": ((), ()),
    "vegetarian": (_MEAT_STEMS + _FISH_STEMS, _MEAT_EXACT),
    "lactose_free": (_DAIRY_STEMS, _DAIRY_EXACT),
    "vegan": (
        _MEAT_STEMS + _FISH_STEMS + _DAIRY_STEMS + _EGG_STEMS,
        _MEAT_EXACT + _DAIRY_EXACT + _EGG_EXACT,
    ),
}

_TOKEN = re.compile(r"[\w']+", re.UNICODE)


def _tokens(text: str) -> list[str]:
    normalized = text.casefold().replace("’", "'").replace("ʼ", "'").replace("`", "'")
    return _TOKEN.findall(normalized)


def find_violations(diet: str, texts: Iterable[str]) -> list[str]:
    """Повертає заборонені слова, знайдені в текстах (порожньо = порушень немає)."""
    stems, exact = _RULES.get(diet, _RULES["none"])
    if not stems and not exact:
        return []

    found: list[str] = []
    for text in texts:
        words = _tokens(text)
        for index, word in enumerate(words):
            hit = word in exact or word.startswith(stems)
            if not hit:
                continue

            previous = words[index - 1] if index > 0 else ""
            if previous.startswith(_PLANT_QUALIFIERS):
                continue  # «кокосове молоко», «оливкова олія»...

            if word not in found:
                found.append(word)

    return found
