package com.example.fridgy.ui

import com.google.gson.JsonParseException
import retrofit2.HttpException
import java.io.IOException
import java.net.SocketTimeoutException

/**
 * Перетворення технічних помилок на зрозумілі повідомлення для користувача.
 * Оригінал помилки (stack trace, текст SDK/Gson) показувати не можна:
 * він записується лише в журнал (Log) у RecipeViewModel.
 */

/** Сервер повернув не три рецепти, хоча список непорожній. */
class InvalidRecipeCountException : Exception()

const val MESSAGE_NO_CONNECTION =
    "Немає з'єднання із сервером. Перевірте мережу."
const val MESSAGE_TIMEOUT =
    "Сервер відповідає надто довго. Спробуйте ще раз."
const val MESSAGE_BAD_RESPONSE =
    "Сервер повернув незрозумілу відповідь. Спробуйте ще раз."
const val MESSAGE_UNKNOWN =
    "Не вдалося обробити відповідь сервера. Спробуйте ще раз."

fun userMessageFor(error: Throwable): String =
    when (error) {

        is HttpException -> when (error.code()) {
            422 -> "Некоректні дані запиту. Перевірте поля й спробуйте ще раз."
            429 -> "Вичерпано денний ліміт AI-запитів. Спробуйте пізніше."
            503 -> "AI-сервіс тимчасово недоступний. Спробуйте пізніше."
            504 -> "AI занадто довго відповідає. Спробуйте ще раз."
            else -> "Помилка сервера. Спробуйте ще раз."
        }

        // SocketTimeoutException є підкласом IOException, тому стоїть першим
        is SocketTimeoutException -> MESSAGE_TIMEOUT

        is IOException -> MESSAGE_NO_CONNECTION

        is JsonParseException, is InvalidRecipeCountException -> MESSAGE_BAD_RESPONSE

        else -> MESSAGE_UNKNOWN
    }
