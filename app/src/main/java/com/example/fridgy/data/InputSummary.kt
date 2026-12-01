package com.example.fridgy.data

/**
 * Короткий підсумок введення для списку історії.
 * Порції та дієта додаються до тексту, схема бази Room не змінюється.
 */
fun buildInputSummary(
    ingredients: List<String>,
    servings: Int? = null,
    diet: Diet = Diet.NONE
): String {

    val extras = listOfNotNull(
        servings?.let { "$it порц." },
        diet.takeIf { it != Diet.NONE }?.label?.lowercase()
    )

    return ingredients.joinToString(", ").take(150) +
        if (extras.isEmpty()) "" else " (" + extras.joinToString(", ") + ")"
}
