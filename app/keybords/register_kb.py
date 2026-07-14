from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def get_city_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура для ввода города с кнопкой геолокации"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="📍 Определить автоматически", request_location=True)  # ← запрос гео
            ],
            [
                KeyboardButton(text="❌ Отмена регистрации")
            ]
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )

# Клавиатура для выбора пола
def get_gender_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=" Мужской"), KeyboardButton(text=" Женский")],
            [KeyboardButton(text=" Другой"), KeyboardButton(text=" Отмена")]
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )

# Клавиатура для выбора кого ищет
def get_looking_for_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=" Мужчин"), KeyboardButton(text=" Женщин")],
            [KeyboardButton(text=" Всех"), KeyboardButton(text=" Отмена")]
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )

def get_bio_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура только с отменой (без пропуска)"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="❌ Отмена регистрации")]
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )

# Inline-клавиатура для подтверждения анкеты
def get_confirmation_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=" Да, всё верно", callback_data="confirm_yes"),
                InlineKeyboardButton(text=" Заполнить заново", callback_data="confirm_no")
            ]
        ]
    )


