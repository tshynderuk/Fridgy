package com.example.fridgy.data

import org.junit.Assert.assertEquals
import org.junit.Test

class InputSummaryTest {

    @Test
    fun withoutExtras_isJustIngredients() {
        assertEquals("курка, рис", buildInputSummary(listOf("курка", "рис")))
    }

    @Test
    fun servingsAndDiet_areAppended() {
        assertEquals(
            "рис, морква (4 порц., вегетаріанське)",
            buildInputSummary(listOf("рис", "морква"), servings = 4, diet = Diet.VEGETARIAN)
        )
    }

    @Test
    fun onlyServings() {
        assertEquals(
            "яйця (1 порц.)",
            buildInputSummary(listOf("яйця"), servings = 1)
        )
    }

    @Test
    fun onlyDiet() {
        assertEquals(
            "макарони (без лактози)",
            buildInputSummary(listOf("макарони"), diet = Diet.LACTOSE_FREE)
        )
    }

    @Test
    fun longIngredientList_isCutTo150Characters() {
        val ingredients = (1..40).map { "продукт$it" }
        val summary = buildInputSummary(ingredients)
        assertEquals(150, summary.length)
    }
}
