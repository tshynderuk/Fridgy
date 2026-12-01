package com.example.fridgy.ui

import android.app.Application
import android.util.Log
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.example.fridgy.data.Diet
import com.example.fridgy.data.HistoryRepository
import com.example.fridgy.data.RecipeRepository
import com.example.fridgy.data.RecipeResponse
import com.example.fridgy.data.local.AppDatabase
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

sealed interface RecipeUiState {

    data object Idle : RecipeUiState

    data object Loading : RecipeUiState

    // Запит зрозумілий, але придатних рецептів немає (це не помилка)
    data object NoResult : RecipeUiState

    data class Success(
        val recipes: List<RecipeResponse>
    ) : RecipeUiState

    // retryable = false для помилок введення: повторювати той самий запит безглуздо,
    // користувач має спершу виправити дані.
    data class Error(
        val message: String,
        val retryable: Boolean = true
    ) : RecipeUiState
}

class RecipeViewModel(application: Application) : AndroidViewModel(application) {

    private val repository = RecipeRepository()

    private val historyRepository = HistoryRepository(
        AppDatabase.getInstance(application).historyDao()
    )

    private val _uiState =
        MutableStateFlow<RecipeUiState>(RecipeUiState.Idle)

    val uiState: StateFlow<RecipeUiState> =
        _uiState.asStateFlow()

    fun findRecipe(
        ingredientsText: String,
        maxTimeText: String,
        servingsText: String = "",
        diet: Diet = Diet.NONE
    ) {
        // Захист від повторного натискання: поки триває запит, новий не стартує
        if (_uiState.value is RecipeUiState.Loading) {
            return
        }

        // Перевірка введення (логіка в RecipeInput.kt, перевіряється unit-тестами)
        val input = when (val check = checkRecipeInput(
            ingredientsText = ingredientsText,
            maxTimeText = maxTimeText,
            servingsText = servingsText
        )) {
            is InputCheck.Invalid -> {
                _uiState.value = RecipeUiState.Error(
                    message = check.message,
                    retryable = false
                )
                return
            }
            is InputCheck.Valid -> check.input
        }

        viewModelScope.launch {

            _uiState.value = RecipeUiState.Loading

            try {

                // Отримання трьох рецептів

                val recipes = repository.getRecipe(
                    ingredients = input.ingredients,
                    maxTimeMinutes = input.maxTimeMinutes,
                    servings = input.servings,
                    diet = diet
                )

                // Порожній список: придатних рецептів немає.
                // Це окремий стан, в історію нічого не зберігається.
                if (recipes.isEmpty()) {
                    _uiState.value = RecipeUiState.NoResult
                    return@launch
                }

                if (recipes.size != 3) {
                    throw InvalidRecipeCountException()
                }

                // Результат валідний. Це єдина точка збереження в історію.
                // Помилка збереження не повинна ховати рецепти від користувача.
                try {
                    historyRepository.saveSuccessful(
                        ingredients = input.ingredients,
                        maxTimeMinutes = input.maxTimeMinutes,
                        recipes = recipes,
                        servings = input.servings,
                        diet = diet
                    )
                } catch (e: CancellationException) {
                    throw e
                } catch (e: Exception) {
                    Log.w(TAG, "Не вдалося зберегти результат в історію", e)
                }

                _uiState.value = RecipeUiState.Success(
                    recipes = recipes
                )

            } catch (e: CancellationException) {

                // Скасування корутини — не помилка користувача
                throw e

            } catch (e: Exception) {

                // Усі помилки (HTTP, мережа, тайм-аут, розбір відповіді) перетворюються
                // на зрозумілий текст. Оригінал (stack trace, текст SDK) лишається лише в журналі.
                Log.w(TAG, "Запит рецептів завершився помилкою", e)

                _uiState.value = RecipeUiState.Error(
                    message = userMessageFor(e)
                )
            }
        }
    }

    private companion object {
        const val TAG = "FridgyRecipes"
    }
}
