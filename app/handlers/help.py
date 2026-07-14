from aiogram import Router, types, F
from aiogram.filters import Command
from sqlalchemy import select
from app.database.main_db import Sessionlocal
from app.database.models import User, Photo
from app.keybords.mein_min import get_main_menu_keyboard


router_help=Router()


@router_help.message(Command("help"))
async def show_profile(message: types.Message):
    await message.answer(
                'ПО всем вопросам обращайтесь к @Mesii_LL'
            )