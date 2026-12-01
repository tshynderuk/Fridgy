package com.example.fridgy.ui

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class RecipeInputTest {

    private fun valid(check: InputCheck): ValidRecipeInput {
        assertTrue("Очікувався коректний ввід, а отримано $check", check is InputCheck.Valid)
        return (check as InputCheck.Valid).input
    }

    private fun invalidMessage(check: InputCheck): String {
        assertTrue("Очікувалась помилка введення, а отримано $check", check is InputCheck.Invalid)
        return (check as InputCheck.Invalid).message
    }

    @Test
    fun validInput_splitsAndTrimsIngredients() {
        val input = valid(checkRecipeInput(" курка , рис,, вершки ", "40", "2"))
        assertEquals(listOf("курка", "рис", "вершки"), input.ingredients)
        assertEquals(40, input.maxTimeMinutes)
        assertEquals(2, input.servings)
    }

    @Test
    fun emptyServings_meansNotSpecified() {
        val input = valid(checkRecipeInput("курка", "40", ""))
        assertNull(input.servings)
        val blank = valid(checkRecipeInput("курка", "40", "   "))
        assertNull(blank.servings)
    }

    @Test
    fun emptyIngredients_isRejected() {
        assertEquals("Введіть хоча б один продукт.", invalidMessage(checkRecipeInput("", "40", "")))
        assertEquals("Введіть хоча б один продукт.", invalidMessage(checkRecipeInput(" , , ", "40", "")))
    }

    @Test
    fun tooManyIngredients_isRejected() {
        val thirtyOne = (1..31).joinToString(",") { "продукт$it" }
        invalidMessage(checkRecipeInput(thirtyOne, "40", ""))
        val thirty = (1..30).joinToString(",") { "продукт$it" }
        valid(checkRecipeInput(thirty, "40", ""))
    }

    @Test
    fun tooLongIngredientName_isRejected() {
        invalidMessage(checkRecipeInput("а".repeat(51), "40", ""))
        valid(checkRecipeInput("а".repeat(50), "40", ""))
    }

    @Test
    fun timeBoundaries() {
        invalidMessage(checkRecipeInput("курка", "4", ""))
        valid(checkRecipeInput("курка", "5", ""))
        valid(checkRecipeInput("курка", "180", ""))
        invalidMessage(checkRecipeInput("курка", "181", ""))
        invalidMessage(checkRecipeInput("курка", "", ""))
        invalidMessage(checkRecipeInput("курка", "двадцять", ""))
    }

    @Test
    fun servingsBoundaries() {
        invalidMessage(checkRecipeInput("курка", "40", "0"))
        assertEquals(1, valid(checkRecipeInput("курка", "40", "1")).servings)
        assertEquals(10, valid(checkRecipeInput("курка", "40", "10")).servings)
        assertEquals(
            "Кількість порцій має бути від 1 до 10.",
            invalidMessage(checkRecipeInput("курка", "40", "11"))
        )
        invalidMessage(checkRecipeInput("курка", "40", "-2"))
        invalidMessage(checkRecipeInput("курка", "40", "два"))
    }
}
