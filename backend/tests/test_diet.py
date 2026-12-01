"""Тести перевірки дієти за словами (ЛР6). Не потребують мережі."""
import pytest

from fridgy.domain.diet import find_violations


@pytest.mark.parametrize(
    "diet, text",
    [
        ("vegetarian", "Куряче філе — 300 г"),
        ("vegetarian", "Свинина — 200 г"),
        ("vegetarian", "М'ясо — 200 г"),
        ("vegetarian", "Філе лосося — 150 г"),
        ("vegetarian", "Фарш — 250 г"),
        ("lactose_free", "Вершки (15-20%) — 150 мл"),
        ("lactose_free", "Сир твердий — 50 г"),
        ("lactose_free", "Вершкове масло — 20 г"),
        ("lactose_free", "Молоко — 200 мл"),
        ("vegan", "Яйця — 3 шт."),
        ("vegan", "Мед — 1 ст. л."),
        ("vegan", "Сир — 50 г"),
        ("vegan", "Курка — 200 г"),
    ],
)
def test_forbidden_products_are_found(diet, text):
    assert find_violations(diet, [text]) != []


@pytest.mark.parametrize(
    "diet, text",
    [
        ("none", "Курка — 200 г"),
        ("vegetarian", "Гриби — 200 г"),  # «риб» не повинно спрацьовувати на «гриби»
        ("vegetarian", "Яйця — 3 шт."),
        ("vegetarian", "Сир — 50 г"),
        ("vegetarian", "Курага — 50 г"),
        ("lactose_free", "Кокосове молоко — 200 мл"),
        ("lactose_free", "Оливкова олія — 2 ст. л."),
        ("lactose_free", "Маслини — 50 г"),
        ("lactose_free", "Сирі яйця — 2 шт."),  # «сирі» не означає «сир»
        ("vegan", "Рослинне масло — 1 ст. л."),
        ("vegan", "Картопля — 300 г"),
        ("vegan", "Фаршировані перці — 2 шт."),
    ],
)
def test_allowed_products_are_not_flagged(diet, text):
    assert find_violations(diet, [text]) == []


def test_apostrophe_variants_are_recognized():
    assert find_violations("vegetarian", ["М’ясо — 100 г"]) != []


def test_unknown_diet_is_treated_as_none():
    assert find_violations("something", ["Курка — 200 г"]) == []


def test_violations_are_listed_without_duplicates():
    result = find_violations("vegetarian", ["Курка — 100 г", "Курка — 50 г"])
    assert result == ["курка"]
