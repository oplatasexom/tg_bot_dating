from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, BufferedInputFile
import asyncio
from app.keybords.view_kb import get_view_keyboard
from app.services.view_service import get_random_pair, save_swipe, check_match
from app.services.user_service import get_user
from app.services.ad_service import (
    should_show_ad, get_random_ad, record_ad_impression,
    increment_view_counter, get_ad_config
)
from app.keybords.mein_min import get_main_menu_keyboard
from app.utils.image_collage import create_collage_opencv

router_view = Router()
active_pairs = {}


def _is_valid_file_id(value: str) -> bool:
    """Проверяет, что строка — это Telegram File ID, а не URL"""
    if not value:
        return False
    # File ID обычно начинается с AgAC, BAAC, CgAC, BQAC и т.д.
    # URL начинается с http:// или https://
    return not value.startswith("http") and len(value) > 20


async def _continue_viewing(message: types.Message, user_tg_id: int):
    """Показ пары без проверки рекламы"""
    print(f"🔍 Текущий пользователь: {user_tg_id}")
    
    pair = await get_random_pair(user_tg_id)
    
    if not pair:
        await message.answer(
            "😔 Анкеты закончились!\n\n"
            "Попробуйте позже или измените параметры поиска в /edit_profile",
            reply_markup=get_main_menu_keyboard()
        )
        return
    
    user1, user2, photo1, photo2 = pair
    
    # ✅ ИСПРАВЛЕНО: используем file_path (так называется поле в вашей модели Photo)
    file_id_1 = photo1.file_path  # ← было file_id, стало file_path
    file_id_2 = photo2.file_path  # ← было file_id, стало file_path
    
    print(f"📸 photo1: {file_id_1}")
    print(f" photo2: {file_id_2}")
    
    active_pairs[user_tg_id] = {
        "user1_id": user1.tg_id,
        "user2_id": user2.tg_id
    }
    
    try:
        collage = await create_collage_opencv(
            message.bot,
            file_id_1,
            file_id_2
        )
        
        # ✅ Отправляем как ДОКУМЕНТ (без сжатия)
        sent_msg = await message.answer_document(
            document=BufferedInputFile(collage.getvalue(), filename="collage.png"),
            caption=(
                f"🔍 <b>Кто нравится больше?</b>\n\n"
                f"1️⃣ {user1.first_name or user1.username}, {user1.city}\n"
                f"2️⃣ {user2.first_name or user2.username}, {user2.city}"
            ),
            parse_mode="HTML",
            reply_markup=get_view_keyboard(user1.tg_id, user2.tg_id)
        )
        
        active_pairs[user_tg_id]["msg_id"] = sent_msg.message_id
        
    except Exception as e:
        print(f"❌ Ошибка при создании коллажа: {e}")
        await message.answer("❌ Ошибка при загрузке фото. Попробуйте ещё раз.")
    
    await increment_view_counter(user_tg_id)


async def show_ad_with_timer(message: types.Message, user_tg_id: int):
    """Показать рекламу с таймером"""
    ad = await get_random_ad()
    
    if not ad:
        await _continue_viewing(message, user_tg_id)
        return
    
    config = await get_ad_config()
    cooldown = config.get("cooldown_seconds", 5)
    
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=f"⏳ Пропустить ({cooldown} сек)", callback_data="ad_waiting")]
        ]
    )
    
    try:
        # ✅ ИСПРАВЛЕНО: проверяем, что media_file_id — это валидный File ID, а не URL
        if ad.media_type == "photo" and _is_valid_file_id(ad.media_file_id):
            sent = await message.answer_photo(
                photo=ad.media_file_id,
                caption=f"📢 <b>Реклама</b>\n\n{ad.caption or ''}",
                parse_mode="HTML",
                reply_markup=keyboard
            )
        elif ad.media_type in ["video", "gif", "animation"] and _is_valid_file_id(ad.media_file_id):
            sent = await message.answer_animation(
                animation=ad.media_file_id,
                caption=f"📢 <b>Реклама</b>\n\n{ad.caption or ''}",
                parse_mode="HTML",
                reply_markup=keyboard
            )
        else:
            # ✅ Фолбэк: отправляем как текст с отключённым превью
            # Если media_file_id — это URL, добавляем его в текст
            extra = ""
            if ad.media_file_id and ad.media_file_id.startswith("http"):
                extra = f"\n\n🔗 {ad.media_file_id}"
            
            sent = await message.answer(
                f"📢 <b>Реклама</b>\n\n{ad.caption or ''}{extra}",
                parse_mode="HTML",
                disable_web_page_preview=True,
                reply_markup=keyboard
            )
    except Exception as e:
        print(f"❌ Ошибка отправки рекламы: {e}")
        # Фолбэк: просто текст
        try:
            sent = await message.answer(
                f"📢 <b>Реклама</b>\n\n{ad.caption or 'Реклама'}",
                parse_mode="HTML",
                disable_web_page_preview=True,
                reply_markup=keyboard
            )
        except Exception:
            await _continue_viewing(message, user_tg_id)
            return
    
    await record_ad_impression(ad.id, user_tg_id, clicked=False)
    
    if user_tg_id not in active_pairs:
        active_pairs[user_tg_id] = {}
    active_pairs[user_tg_id]["ad_msg_id"] = sent.message_id
    
    # Таймер
    for i in range(cooldown, 0, -1):
        await asyncio.sleep(1)
        try:
            new_kb = InlineKeyboardMarkup(
                inline_keyboard=[[InlineKeyboardButton(text=f" Пропустить ({i-1} сек)", callback_data="ad_waiting")]]
            )
            await sent.edit_reply_markup(reply_markup=new_kb)
        except Exception:
            pass
    
    skip_kb = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="⏩ Пропустить рекламу", callback_data="ad_skip")]]
    )
    
    try:
        await sent.edit_reply_markup(reply_markup=skip_kb)
        active_pairs[user_tg_id]["ad_ready"] = True
    except Exception:
        pass


@router_view.message(Command("view"))
@router_view.message(F.text == "🔍 Начать просмотр")
async def start_viewing(message: types.Message):
    user_tg_id = message.from_user.id
    
    if await should_show_ad(user_tg_id):
        await show_ad_with_timer(message, user_tg_id)
        return
    
    await _continue_viewing(message, user_tg_id)


@router_view.callback_query(F.data == "ad_skip")
async def skip_ad(callback: types.CallbackQuery):
    user_tg_id = callback.from_user.id
    
    try:
        ad_msg_id = active_pairs.get(user_tg_id, {}).get("ad_msg_id")
        if ad_msg_id:
            await callback.bot.delete_message(user_tg_id, ad_msg_id)
    except Exception:
        pass
    
    await callback.answer("✅ Реклама пропущена")
    await start_viewing(callback.message)


@router_view.callback_query(F.data == "ad_waiting")
async def ad_waiting(callback: types.CallbackQuery):
    await callback.answer("⏳ Подождите, рекламу нельзя пропустить!", show_alert=True)


@router_view.callback_query(F.data.startswith("like_left_"))
async def like_left(callback: types.CallbackQuery):
    await _handle_like(callback, int(callback.data.split("_")[2]))


@router_view.callback_query(F.data.startswith("like_right_"))
async def like_right(callback: types.CallbackQuery):
    await _handle_like(callback, int(callback.data.split("_")[2]))


async def _handle_like(callback: types.CallbackQuery, liked_user_id: int):
    user_tg_id = callback.from_user.id
    pair_data = active_pairs.get(user_tg_id)
    
    if not pair_data:
        await callback.answer("Сессия истекла. Начните заново /view", show_alert=True)
        return
    
    user1_id = pair_data["user1_id"]
    user2_id = pair_data["user2_id"]
    other_user_id = user2_id if liked_user_id == user1_id else user1_id
    
    await save_swipe(user_tg_id, liked_user_id, "like")
    await save_swipe(user_tg_id, other_user_id, "skip")
    
    try:
        await callback.bot.delete_message(user_tg_id, pair_data["msg_id"])
    except Exception:
        pass
    
    await callback.message.delete()
    del active_pairs[user_tg_id]
    
    if await check_match(user_tg_id, liked_user_id):
        await _notify_match(callback, user_tg_id, liked_user_id)
    else:
        await callback.answer("❤️ Лайк поставлен!")
        await start_viewing(callback.message)


@router_view.callback_query(F.data == "skip_both")
async def skip_both(callback: types.CallbackQuery):
    user_tg_id = callback.from_user.id
    pair_data = active_pairs.get(user_tg_id)
    
    if not pair_data:
        await callback.answer("Сессия истекла. Начните заново /view", show_alert=True)
        return
    
    await save_swipe(user_tg_id, pair_data["user1_id"], "skip")
    await save_swipe(user_tg_id, pair_data["user2_id"], "skip")
    
    try:
        await callback.bot.delete_message(user_tg_id, pair_data["msg_id"])
    except Exception:
        pass
    
    await callback.message.delete()
    await callback.answer("⏩ Пропущено")
    del active_pairs[user_tg_id]
    await start_viewing(callback.message)


async def _notify_match(callback: types.CallbackQuery, user_tg_id: int, liked_user_id: int):
    liked_user = await get_user(liked_user_id)
    current_user = await get_user(user_tg_id)
    
    name = liked_user.first_name or liked_user.username
    current_name = current_user.first_name or current_user.username
    
    await callback.message.answer(
        f"🎉 <b>Взаимная симпатия!</b>\n\n"
        f"❤️ {name} тоже понравился(ась) вам!\n\n"
        f"📱 Контакт: @{liked_user.username or 'нет username'}\n\n"
        f"✏️ Напишите ему/ей первым(ой)!",
        parse_mode="HTML",
        reply_markup=get_main_menu_keyboard()
    )
    
    try:
        await callback.bot.send_message(
            chat_id=liked_user_id,
            text=f"🎉 <b>Взаимная симпатия!</b>\n\n"
                 f"❤️ {current_name} тоже понравился(ась) вам!\n\n"
                 f"📱 Контакт: @{current_user.username or 'нет username'}",
            parse_mode="HTML"
        )
    except Exception as e:
        print(f"❌ Не удалось отправить уведомление: {e}")