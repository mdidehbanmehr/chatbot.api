from __future__ import annotations

from typing import Any, AsyncIterator, List, Optional
from uuid import UUID

from fastapi import HTTPException, status
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.messages.base import BaseMessage
from langchain_core.outputs import ChatGenerationChunk
from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.chat_repository import ChatRepository
from app.types.chat import ChatMessage


class ChatService:
    def __init__(self, llm: BaseChatModel) -> None:
        if not hasattr(llm, "astream"):
            raise ValueError("LLM implementation must support streaming via astream()")
        self._llm = llm

    async def stream_chat(
        self,
        *,
        session: AsyncSession,
        prompt: str,
        chat_id: Optional[UUID] = None,
    ) -> AsyncIterator[str]:
        repository = ChatRepository(session)

        chat = None
        if chat_id is not None:
            chat = await repository.get_by_id(chat_id)
            if chat is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Chat with id {chat_id} not found",
                )
            messages: List[ChatMessage] = list(chat.messages)
            messages.append({"role": "user", "content": prompt})
            chat = await repository.update_messages(chat, messages)
        else:
            messages = [{"role": "user", "content": prompt}]
            chat = await repository.create_chat(messages)

        langchain_messages = self._to_langchain_messages(messages)

        accumulated_response: List[str] = []
        yield self._format_sse("chat_id", str(chat.id))

        async for chunk in self._llm.astream(langchain_messages):
            token = self._extract_token(chunk)
            if not token:
                continue
            accumulated_response.append(token)
            yield self._format_sse("token", token)

        final_response = "".join(accumulated_response)
        messages.append({"role": "assistant", "content": final_response})
        await repository.update_messages(chat, messages)
        yield self._format_sse("end", "complete")

    @staticmethod
    def _to_langchain_messages(messages: List[ChatMessage]) -> List[BaseMessage]:
        lc_messages: List[BaseMessage] = []
        for message in messages:
            if message["role"] == "user":
                lc_messages.append(HumanMessage(content=message["content"]))
            else:
                lc_messages.append(AIMessage(content=message["content"]))
        return lc_messages

    @staticmethod
    def _extract_token(chunk: ChatGenerationChunk) -> str:
        if chunk is None:
            return ""

        content: Any
        if hasattr(chunk, "message") and getattr(chunk, "message") is not None:
            content = getattr(chunk.message, "content", "")
        else:
            content = getattr(chunk, "content", "")

        if content is None:
            return ""
        if isinstance(content, str):
            return content
        if isinstance(content, list):
            return "".join(part.get("text", "") for part in content)
        return ""

    @staticmethod
    def _format_sse(event: str, data: str) -> str:
        safe_data = data.replace("\n", "\ndata: ")
        return f"event: {event}\ndata: {safe_data}\n\n"
