package com.example.fridgy.ui

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.example.fridgy.data.Diet
import com.example.fridgy.data.HistoryRepository
import com.example.fridgy.data.RecipeRepository
import com.example.fridgy.data.RecipeResponse
import com.example.fridgy.data.local.AppDatabase
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import retrofit2.HttpException
import java.io.IOException
import java.net.SocketTimeoutException

sealed interface RecipeUiState {

    data object Idle : RecipeUiState

    data object Loading : RecipeUiState

    // Запит зрозумілий, але придатних рецептів немає (це не помилка)
    data object NoResult : RecipeUiState

    data class Success(
        val recipes: List<RecipeResponse>
    ) : RecipeUiState

    data class Error(
        val message: String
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
        if (_uiState.value is RecipeUiState.Loading) {
            return
        }

        val ingredients = ingredientsText
            .split(",")
            .map { it.trim() }
            .filter { it.isNotEmpty() }

        val maxTime = maxTimeText.trim().toIntOrNull()

        // Перевірка продуктів

        if (ingredients.isEmpty()) {
            _uiState.value = RecipeUiState.Error(
                "Введіть хоча б один продукт."
            )
            return
        }

        if (ingredients.size > 30 ||
            ingredients.any { it.length > 50 }
        ) {
            _uiState.value = RecipeUiState.Error(
                "Вкажіть до 30 продуктів, не більше 50 символів кожен."
            )
            return
        }

        // Перевірка часу

        if (maxTime == null || maxTime !in 5..180) {
            _uiState.value = RecipeUiState.Error(
                "Вкажіть час приготування від 5 до 180 хвилин."
            )
            return
        }

        // Перевірка порцій (поле необов'язкове)

        val servings: Int? = servingsText.trim().takeIf { it.isNotEmpty() }?.let {
            it.toIntOrNull()
        }

        if (servingsText.isNotBlank() && (servings == null || servings !in 1..10)) {
            _uiState.value = RecipeUiState.Error(
                "Кількість порцій має бути від 1 до 10."
            )
            return
        }

        viewModelScope.launch {

            _uiState.value = RecipeUiState.Loading

            try {

                // Отримання трьох рецептів

                val recipes = repository.getRecipe(
                    ingredients = ingredients,
                    maxTimeMinutes = maxTime,
                    servings = servings,
                    diet = diet
                )

                // Порожній список: придатних рецептів немає.
                // Це окремий стан, у історію нічого не зберігається.
                if (recipes.isEmpty()) {
                    _uiState.value = RecipeUiState.NoResult
                    return@launch
                }

                if (recipes.size != 3) {
                    throw IllegalStateException(
                        "Сервер повернув некоректну кількість рецептів."
                    )
                }

                // Результат валідний. Це єдина точка збереження в історію.
                // Помилка збереження не повинна ховати рецепти від користувача.
                try {
                    historyRepository.saveSuccessful(
                        ingredients = ingredients,
                        maxTimeMinutes = maxTime,
                        recipes = recipes,
                        servings = servings,
                        diet = diet
                    )
                } catch (e: Exception) {
                    // Історія недоступна, але основний сценарій продовжується
                }

                _uiState.value = RecipeUiState.Success(
                    recipes = recipes
                )

            } catch (e: HttpException) {

                // Обробка HTTP-помилок (у базу нічого не зберігається)

                val message = when (e.code()) {

                    422 -> "Некоректні дані запиту. Перевірте поля й спробуйте ще раз."

                    429 -> "Вичерпано денний ліміт AI-запитів. Спробуйте пізніше."

                    503 -> "AI-сервіс тимчасово недоступний. Спробуйте пізніше."

                    504 -> "AI занадто довго відповідає. Спробуйте ще раз."

                    else -> "Помилка сервера. Спробуйте ще раз."
                }

                _uiState.value = RecipeUiState.Error(message)

            } catch (e: SocketTimeoutException) {

                // Сервер не відповів за відведений час (повільний AI)

                _uiState.value = RecipeUiState.Error(
                    "Сервер відповідає надто довго. Спробуйте ще раз."
                )

            } catch (e: IOException) {

                // Помилка мережі

                _uiState.value = RecipeUiState.Error(
                    "Немає з'єднання із сервером. Перевірте мережу."
                )

            } catch (e: Exception) {

                // Інші помилки

                _uiState.value = RecipeUiState.Error(
                    e.message ?: "Не вдалося обробити відповідь сервера."
                )
            }
        }
    }
}