from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery, TelegramObject
from sqlalchemy.ext.asyncio import AsyncSession

from database.connection import async_session
from services.auth import AuthService
from models.user import User

class AuthMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        # Skip for registration flow
        if isinstance(event, Message) and event.text:
            if event.text.startswith("/start") or "qeydiyyat" in event.text.lower() or "PIN" in event.text:
                data["session"] = async_session()
                return await handler(event, data)
        
        # Get user from telegram
        telegram_id = None
        if isinstance(event, (Message, CallbackQuery)):
            telegram_id = event.from_user.id
        
        if not telegram_id:
            return await handler(event, data)
        
        async with async_session() as session:
            user = await AuthService.get_user_by_telegram_id(session, telegram_id)
            if user and not user.is_blocked:
                data["user"] = user
                data["session"] = session
            else:
                data["user"] = None
                data["session"] = session
        
        return await handler(event, data)
