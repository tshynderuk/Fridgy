package com.example.fridgy.data

/**
 * Дієтичне обмеження для запиту рецептів.
 * apiValue — значення, яке очікує backend (поле diet).
 */
enum class Diet(val apiValue: String, val label: String) {
    NONE("none", "Без обмежень"),
    VEGETARIAN("vegetarian", "Вегетаріанське"),
    VEGAN("vegan", "Веганське"),
    LACTOSE_FREE("lactose_free", "Без лактози")
}
