from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def get_main_menu_keyboard() -> ReplyKeyboardMarkup:
    """Главное меню бота (Reply кнопки внизу экрана)"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="👤 Аккаунт"),
                
            ],
            
        ],
        resize_keyboard=True,  # Автоматический размер кнопок
        one_time_keyboard=False  # Кнопки не исчезают после нажатия
    )