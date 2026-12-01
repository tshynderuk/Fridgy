package com.example.fridgy.data

data class RecipeRequest(
    val ingredients: List<String>,
    val max_time_minutes: Int,
    // null — користувач не вказував порції (Gson не додає null у JSON)
    val servings: Int? = null,
    val diet: String = "none"
)
