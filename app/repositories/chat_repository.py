from __future__ import annotations

from typing import List, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.chat import Chat
from app.types.chat import ChatMessage


class ChatRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, chat_id: UUID) -> Optional[Chat]:
        result = await self._session.execute(select(Chat).where(Chat.id == chat_id))
        chat: Optional[Chat] = result.scalar_one_or_none()
        return chat

    async def create_chat(self, messages: List[ChatMessage]) -> Chat:
        chat = Chat(messages=messages)
        self._session.add(chat)
        await self._session.commit()
        await self._session.refresh(chat)
        return chat

    async def update_messages(self, chat: Chat, messages: List[ChatMessage]) -> Chat:
        chat.messages = messages
        await self._session.commit()
        await self._session.refresh(chat)
        return chat
