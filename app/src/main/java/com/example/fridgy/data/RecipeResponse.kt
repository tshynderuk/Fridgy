
package com.example.fridgy.data

data class RecipeResponse(
    val recipe_name: String,
    val cooking_time_minutes: Int,
    val ingredients: List<String>,
    val instructions: List<String>,
    val source: String,
    // Старі записи історії не мають цього поля, тоді значення null
    val servings: Int? = null
)
