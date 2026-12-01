"""HTTP-тести нових полів і стану «немає результату» (ЛР6). Без мережі."""
import pytest
from fastapi.testclient import TestClient

from fridgy.api.dependencies import get_provider, get_settings
from fridgy.core.config import Settings
from fridgy.infrastructure.providers.mock_provider import MockProvider
from main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def isolated_dependencies():
    app.dependency_overrides[get_settings] = lambda: Settings(
        provider="mock", ai_timeout_s=5
    )
    app.dependency_overrides[get_provider] = lambda: MockProvider()
    yield
    app.dependency_overrides.clear()


BASE = {"ingredients": ["рис", "морква"], "max_time_minutes": 40}


def test_request_without_new_fields_has_the_old_response_shape():
    response = client.post("/recipe", json=BASE)

    assert response.status_code == 200
    assert set(response.json()[0]) == {
        "recipe_name",
        "cooking_time_minutes",
        "ingredients",
        "instructions",
        "source",
    }


def test_servings_are_returned_in_every_recipe():
    response = client.post("/recipe", json={**BASE, "servings": 4})

    assert response.status_code == 200
    assert [r["servings"] for r in response.json()] == [4, 4, 4]


@pytest.mark.parametrize("servings", [0, -1, 11, "abc"])
def test_invalid_servings_are_rejected(servings):
    response = client.post("/recipe", json={**BASE, "servings": servings})

    assert response.status_code == 422


def test_unknown_diet_is_rejected():
    response = client.post("/recipe", json={**BASE, "diet": "keto"})

    assert response.status_code == 422


@pytest.mark.parametrize("diet", ["none", "vegetarian", "vegan", "lactose_free"])
def test_known_diets_are_accepted(diet):
    response = client.post("/recipe", json={**BASE, "diet": diet})

    assert response.status_code == 200


def test_non_food_products_return_empty_list_with_status_200():
    body = {"ingredients": ["пластилін", "цвях", "мило"], "max_time_minutes": 30}

    response = client.post("/recipe", json=body)

    assert response.status_code == 200
    assert response.json() == []
