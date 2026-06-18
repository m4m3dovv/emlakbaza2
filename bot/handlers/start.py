from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from bot.keyboards.main_menu import main_menu_keyboard
from services.auth import AuthService
from database.connection import async_session

router = Router()

@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext):
    async with async_session() as db:
        user = await AuthService.get_user_by_telegram_id(db, message.from_user.id)
        if user:
            await message.answer(f"👋 Xoş gəlmisiniz, {user.full_name}!\n\n🏠 Makler CRM sistemindəsiniz.", reply_markup=main_menu_keyboard())
        else:
            await message.answer("👋 Salam! Qeydiyyat üçün ad və soyadınızı daxil edin:")
            await state.set_state("registration:full_name")
