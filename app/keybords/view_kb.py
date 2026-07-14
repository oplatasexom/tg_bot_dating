from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton



def get_view_keyboard(user1_id: int, user2_id: int) -> InlineKeyboardMarkup:
    """Клавиатура для выбора: левая, правая, пропустить"""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="❤️ 1",
                    callback_data=f"like_left_{user1_id}"
                ),
                InlineKeyboardButton(
                    text="❤️ 2",
                    callback_data=f"like_right_{user2_id}"
                )
            ],
            [
                InlineKeyboardButton(
                    text="⏩ Пропустить",
                    callback_data="skip_both"
                )
            ]
        ]
    )