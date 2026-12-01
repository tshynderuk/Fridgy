"""Тести промпту Gemini (ЛР6): порції, дієта, нехарчові продукти."""
from fridgy.domain.models import RecipeQuery
from fridgy.infrastructure.providers.gemini_provider import build_prompt


def prompt(**kwargs):
    base = {"ingredients": ["рис"], "max_time_minutes": 40}
    return build_prompt(RecipeQuery(**{**base, **kwargs}))


def test_default_prompt_keeps_the_old_servings_line():
    assert "Кількість порцій: 1–2." in prompt()


def test_prompt_contains_requested_servings():
    text = prompt(servings=4)

    assert "Кількість порцій: 4." in text
    assert "1–2" not in text


def test_prompt_contains_diet_instruction():
    assert "вегетаріанська" in prompt(diet="vegetarian")
    assert "веганська" in prompt(diet="vegan")
    assert "без лактози" in prompt(diet="lactose_free")


def test_prompt_without_diet_has_no_diet_instruction():
    assert "Дієта:" not in prompt()


def test_prompt_asks_for_empty_list_for_non_food():
    text = prompt(ingredients=["мило"])

    assert "ПОРОЖНІЙ список" in text
    assert "Нехарчові предмети" in text


def test_prompt_tells_ai_to_ignore_products_that_conflict_with_the_diet():
    text = prompt(ingredients=["сир", "рис"], diet="lactose_free")

    assert "суперечать цій дієті" in text
    assert "НЕ використовуй їх" in text


def test_prompt_without_diet_has_no_conflict_note():
    assert "суперечать цій дієті" not in prompt()
