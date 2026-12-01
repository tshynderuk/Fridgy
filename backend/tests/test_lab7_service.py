"""Тест, доданий у ЛР7 після того, як регресійна оцінка знайшла дефект:
модель сама вказувала servings у відповіді на запит без порцій."""
import asyncio

from fridgy.domain.models import Recipe, RecipeQuery
from fridgy.infrastructure.providers.mock_provider import MockProvider
from fridgy.services.recipe_service import RecipeService


def three_with_servings(servings):
    return [
        Recipe(
            name=f"Страва {n}",
            cooking_time_minutes=20,
            ingredients=["Рис — 100 г"],
            instructions=["Крок 1", "Крок 2", "Крок 3"],
            source="mock",
            servings=servings,
        )
        for n in ("А", "Б", "В")
    ]


def run(query, recipes):
    service = RecipeService(MockProvider(recipes=recipes), timeout_s=5)
    return asyncio.run(service.suggest(query))


def test_servings_are_dropped_when_user_did_not_ask_for_them():
    # Модель сама заповнила servings=2, хоча користувач порцій не просив
    query = RecipeQuery(ingredients=["рис"], max_time_minutes=40)

    result = run(query, three_with_servings(2))

    assert [r.servings for r in result] == [None, None, None]


def test_servings_are_kept_when_user_asked_for_them():
    query = RecipeQuery(ingredients=["рис"], max_time_minutes=40, servings=4)

    result = run(query, three_with_servings(4))

    assert [r.servings for r in result] == [4, 4, 4]
