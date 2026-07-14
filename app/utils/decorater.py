from functools import wraps
from aiogram import types
from app.services.user_service import is_registered

def require_registration(handler):
    """Декоратор: допускает только зарегистрированных пользователей"""
    @wraps(handler)
    async def wrapper(message: types.Message, *args, **kwargs):
        tg_id = message.from_user.id
        
        if not await is_registered(tg_id):
            await message.answer(
                "❌ Вы не зарегистрированы!\n"
                "Нажмите /register чтобы создать анкету"
            )
            return
        
        return await handler(message, *args, **kwargs)
    
    return wrapper


def require_not_registered(handler):
    """Декоратор: только для НЕ зарегистрированных"""
    @wraps(handler)
    async def wrapper(message: types.Message, *args, **kwargs):
        tg_id = message.from_user.id
        
        if await is_registered(tg_id):
            await message.answer(
                "❌ Вы уже зарегистрированы!\n"
                "Для редактирования используйте /edit_profile"
            )
            return
        
        return await handler(message, *args, **kwargs)
    
    return wrapper