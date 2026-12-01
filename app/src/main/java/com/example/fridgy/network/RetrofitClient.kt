
package com.example.fridgy.network

import okhttp3.OkHttpClient
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import java.util.concurrent.TimeUnit

object RetrofitClient {

    private const val BASE_URL = "http://10.0.2.2:8000/"

    // Час очікування. Backend обриває AI-запит через 45 с, тому клієнт
    // чекає довше (60 с) і встигає показати справжню причину помилки.
    // Раніше використовувався стандартний таймаут OkHttp (10 с), який
    // коротший за типову відповідь Gemini.
    private val httpClient: OkHttpClient by lazy {
        OkHttpClient.Builder()
            .connectTimeout(10, TimeUnit.SECONDS)
            .readTimeout(60, TimeUnit.SECONDS)
            .writeTimeout(60, TimeUnit.SECONDS)
            .build()
    }

    val api: FridgyApi by lazy {
        Retrofit.Builder()
            .baseUrl(BASE_URL)
            .client(httpClient)
            .addConverterFactory(GsonConverterFactory.create())
            .build()
            .create(FridgyApi::class.java)
    }
}
