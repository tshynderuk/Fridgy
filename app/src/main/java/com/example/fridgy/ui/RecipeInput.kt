package com.example.fridgy.ui

/**
 * Перевірка введення користувача (чиста логіка без Android).
 * Винесена з RecipeViewModel, щоб її можна було перевірити unit-тестами.
 */

data class ValidRecipeInput(
    val ingredients: List<String>,
    val maxTimeMinutes: Int,
    val servings: Int?
)

sealed interface InputCheck {

    data class Valid(val input: ValidRecipeInput) : InputCheck

    data class Invalid(val message: String) : InputCheck
}

const val MAX_INGREDIENTS = 30
const val MAX_INGREDIENT_LENGTH = 50
const val MIN_TIME_MINUTES = 5
const val MAX_TIME_MINUTES = 180
const val MIN_SERVINGS = 1
const val MAX_SERVINGS = 10

fun checkRecipeInput(
    ingredientsText: String,
    maxTimeText: String,
    servingsText: String
): InputCheck {

    val ingredients = ingredientsText
        .split(",")
        .map { it.trim() }
        .filter { it.isNotEmpty() }

    if (ingredients.isEmpty()) {
        return InputCheck.Invalid("Введіть хоча б один продукт.")
    }

    if (ingredients.size > MAX_INGREDIENTS ||
        ingredients.any { it.length > MAX_INGREDIENT_LENGTH }
    ) {
        return InputCheck.Invalid(
            "Вкажіть до 30 продуктів, не більше 50 символів кожен."
        )
    }

    val maxTime = maxTimeText.trim().toIntOrNull()

    if (maxTime == null || maxTime !in MIN_TIME_MINUTES..MAX_TIME_MINUTES) {
        return InputCheck.Invalid(
            "Вкажіть час приготування від 5 до 180 хвилин."
        )
    }

    // Порції необов'язкові: порожнє поле означає «не вказано»
    val servings: Int? = servingsText.trim()
        .takeIf { it.isNotEmpty() }
        ?.toIntOrNull()

    if (servingsText.isNotBlank() &&
        (servings == null || servings !in MIN_SERVINGS..MAX_SERVINGS)
    ) {
        return InputCheck.Invalid("Кількість порцій має бути від 1 до 10.")
    }

    return InputCheck.Valid(
        ValidRecipeInput(
            ingredients = ingredients,
            maxTimeMinutes = maxTime,
            servings = servings
        )
    )
}
