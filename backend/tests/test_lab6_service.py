"""Тести нової поведінки сервісу (ЛР6): порції, дієта, «немає результату»."""
import asyncio

import pytest

from fridgy.domain.errors import InvalidProviderResponseError
from fridgy.domain.models import Recipe, RecipeQuery
from fridgy.infrastructure.providers.mock_provider import MockProvider
from fridgy.services.recipe_service import RecipeService


def make_recipe(name, ingredients=None, servings=None, minutes=20):
    return Recipe(
        name=name,
        cooking_time_minutes=minutes,
        ingredients=ingredients or ["Рис — 100 г"],
        instructions=["Крок 1", "Крок 2", "Крок 3"],
        source="mock",
        servings=servings,
    )


def three(servings=None, ingredients=None):
    return [
        make_recipe(f"Страва {n}", ingredients=ingredients, servings=servings)
        for n in ("А", "Б", "В")
    ]


def run(query, recipes):
    service = RecipeService(MockProvider(recipes=recipes), timeout_s=5)
    return asyncio.run(service.suggest(query))


def test_empty_list_means_no_result_not_error():
    query = RecipeQuery(ingredients=["мило"], max_time_minutes=30)

    assert run(query, []) == []


def test_query_without_new_fields_behaves_as_before():
    query = RecipeQuery(ingredients=["рис"], max_time_minutes=40)

    result = run(query, three())

    assert len(result) == 3


def test_servings_must_match_the_request():
    query = RecipeQuery(ingredients=["рис"], max_time_minutes=40, servings=4)

    assert len(run(query, three(servings=4))) == 3

    with pytest.raises(InvalidProviderResponseError):
        run(query, three(servings=2))


def test_missing_servings_in_answer_is_rejected_when_requested():
    query = RecipeQuery(ingredients=["рис"], max_time_minutes=40, servings=4)

    with pytest.raises(InvalidProviderResponseError):
        run(query, three(servings=None))


def test_vegetarian_diet_rejects_meat():
    query = RecipeQuery(ingredients=["рис"], max_time_minutes=40, diet="vegetarian")

    with pytest.raises(InvalidProviderResponseError):
        run(query, three(ingredients=["Куряче філе — 300 г"]))


def test_vegetarian_diet_accepts_mushrooms():
    query = RecipeQuery(ingredients=["рис"], max_time_minutes=40, diet="vegetarian")

    assert len(run(query, three(ingredients=["Гриби — 200 г"]))) == 3


def test_lactose_free_rejects_cream():
    query = RecipeQuery(ingredients=["рис"], max_time_minutes=40, diet="lactose_free")

    with pytest.raises(InvalidProviderResponseError):
        run(query, three(ingredients=["Вершки — 100 мл"]))


def test_vegan_rejects_eggs():
    query = RecipeQuery(ingredients=["рис"], max_time_minutes=40, diet="vegan")

    with pytest.raises(InvalidProviderResponseError):
        run(query, three(ingredients=["Яйця — 2 шт."]))


def test_mock_provider_returns_empty_list_for_non_food():
    query = RecipeQuery(ingredients=["пластилін", "цвях", "мило"], max_time_minutes=30)
    service = RecipeService(MockProvider(), timeout_s=5)

    assert asyncio.run(service.suggest(query)) == []


def test_mock_provider_passes_servings_to_recipes():
    query = RecipeQuery(ingredients=["рис"], max_time_minutes=40, servings=3)
    service = RecipeService(MockProvider(), timeout_s=5)

    result = asyncio.run(service.suggest(query))

    assert [r.servings for r in result] == [3, 3, 3]
