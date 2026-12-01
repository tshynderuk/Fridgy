"""Доменні моделі. Не залежать від Pydantic, FastAPI чи AI SDK."""
from dataclasses import dataclass


@dataclass(frozen=True)
class RecipeQuery:
    """Що просить користувач.

    servings — на скільки порцій готувати (None: як до ЛР6, без уточнення).
    diet — дієтичне обмеження: none, vegetarian, vegan, lactose_free.
    """

    ingredients: list[str]
    max_time_minutes: int
    servings: int | None = None
    diet: str = "none"


@dataclass(frozen=True)
class Recipe:
    """Один рецепт у доменному вигляді.

    source — хто створив рецепт: "gemini" (справжній AI) або "mock" (підробка).
    servings — на скільки порцій розрахований рецепт (може бути None).
    """

    name: str
    cooking_time_minutes: int
    ingredients: list[str]
    instructions: list[str]
    source: str = "unknown"
    servings: int | None = None
