package com.example.fridgy.ui

import com.google.gson.JsonSyntaxException
import okhttp3.ResponseBody
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Test
import retrofit2.HttpException
import retrofit2.Response
import java.io.IOException
import java.net.ConnectException
import java.net.SocketTimeoutException
import java.net.UnknownHostException

class ErrorMessagesTest {

    private fun http(code: Int): HttpException =
        HttpException(Response.error<Any>(code, ResponseBody.create(null, "")))

    @Test
    fun httpCodes_mapToUnderstandableMessages() {
        assertEquals(
            "Некоректні дані запиту. Перевірте поля й спробуйте ще раз.",
            userMessageFor(http(422))
        )
        assertEquals(
            "Вичерпано денний ліміт AI-запитів. Спробуйте пізніше.",
            userMessageFor(http(429))
        )
        assertEquals(
            "AI-сервіс тимчасово недоступний. Спробуйте пізніше.",
            userMessageFor(http(503))
        )
        assertEquals(
            "AI занадто довго відповідає. Спробуйте ще раз.",
            userMessageFor(http(504))
        )
        assertEquals(
            "Помилка сервера. Спробуйте ще раз.",
            userMessageFor(http(502))
        )
        assertEquals(
            "Помилка сервера. Спробуйте ще раз.",
            userMessageFor(http(500))
        )
    }

    @Test
    fun timeout_isNotReportedAsNoConnection() {
        assertEquals(MESSAGE_TIMEOUT, userMessageFor(SocketTimeoutException("timeout")))
    }

    @Test
    fun networkErrors_mapToNoConnection() {
        assertEquals(MESSAGE_NO_CONNECTION, userMessageFor(IOException("boom")))
        assertEquals(MESSAGE_NO_CONNECTION, userMessageFor(ConnectException("refused")))
        assertEquals(MESSAGE_NO_CONNECTION, userMessageFor(UnknownHostException("host")))
    }

    @Test
    fun brokenJson_doesNotLeakTechnicalText() {
        val message = userMessageFor(
            JsonSyntaxException("com.google.gson.stream.MalformedJsonException at line 1")
        )
        assertEquals(MESSAGE_BAD_RESPONSE, message)
        assertFalse(message.contains("gson", ignoreCase = true))
        assertFalse(message.contains("Exception"))
    }

    @Test
    fun wrongRecipeCount_isUnderstandable() {
        assertEquals(MESSAGE_BAD_RESPONSE, userMessageFor(InvalidRecipeCountException()))
    }

    @Test
    fun unexpectedException_doesNotShowItsText() {
        val message = userMessageFor(
            IllegalStateException("java.lang.NullPointerException at com.example.Secret.kt:42")
        )
        assertEquals(MESSAGE_UNKNOWN, message)
        assertFalse(message.contains("NullPointer"))
        assertFalse(message.contains("Secret"))
    }
}
