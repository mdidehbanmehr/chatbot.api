from functools import lru_cache

from langchain_openai import ChatOpenAI

from app.core.settings import settings
from app.services.chat_service import ChatService


@lru_cache(maxsize=1)
def get_llm() -> ChatOpenAI:
    return ChatOpenAI(
        model=settings.openai_model,
        temperature=0.1,
        streaming=True,
        api_key=settings.openai_api_key,
        model_kwargs={"reasoning_effort": "minimal"},
    )


def get_chat_service() -> ChatService:
    return ChatService(get_llm())
