from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def get_edit_menu_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура для выбора что редактировать"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="1️⃣ Город"),
                KeyboardButton(text="2️⃣ Мой пол")
            ],
            [
                KeyboardButton(text="3️⃣ Кого ищу"),
                KeyboardButton(text="4️⃣ Фото")
            ],
            [
                KeyboardButton(text="5️⃣ Описание"),
                KeyboardButton(text="❌ Отмена")
            ]
        ],
        resize_keyboard=True,
        input_field_placeholder="Выберите пункт меню..."
    )


def get_cancel_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура с кнопками Назад и Отмена"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="🔙 Назад"),
                KeyboardButton(text="❌ Отмена")
            ]
        ],
        resize_keyboard=True
    )


def get_gender_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура для выбора пола"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="👨 Мужской"),
                KeyboardButton(text="👩 Женский")
            ],
            [
                KeyboardButton(text="🌈 Другой")
            ],
            [
                KeyboardButton(text="🔙 Назад"),
                KeyboardButton(text="❌ Отмена")
            ]
        ],
        resize_keyboard=True
    )


def get_looking_for_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура для выбора кого ищет"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="👨 Мужчин"),
                KeyboardButton(text="👩 Женщин")
            ],
            [
                KeyboardButton(text="🌈 Всех")
            ],
            [
                KeyboardButton(text="🔙 Назад"),
                KeyboardButton(text="❌ Отмена")
            ]
        ],
        resize_keyboard=True
    )