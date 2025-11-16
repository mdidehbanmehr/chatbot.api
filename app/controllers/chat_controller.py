from __future__ import annotations

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_chat_service
from app.db.session import get_session
from app.schemas.chat import ChatRequest
from app.services.chat_service import ChatService

router = APIRouter(prefix="/api/v1", tags=["chat"])


@router.post("/chat", response_class=StreamingResponse)
async def chat(
    payload: ChatRequest,
    session: AsyncSession = Depends(get_session),
    service: ChatService = Depends(get_chat_service),
) -> StreamingResponse:
    stream = service.stream_chat(session=session, prompt=payload.prompt, chat_id=payload.chat_id)
    return StreamingResponse(stream, media_type="text/event-stream")
