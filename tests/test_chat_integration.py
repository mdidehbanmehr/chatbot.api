from __future__ import annotations
import os
from typing import Dict, List

import pytest
import sqlalchemy as sa
from dotenv import load_dotenv
from httpx import ASGITransport, AsyncClient

load_dotenv()

from app.db.session import AsyncSessionMaker  # noqa: E402
from app.main import app  # noqa: E402
from app.models.chat import Chat  # noqa: E402


REQUIRES_OPENAI = bool(os.getenv("OPENAI_API_KEY")) and os.getenv("OPENAI_API_KEY") not in {"changeme", "test-key"}
REQUIRES_DATABASE = bool(os.getenv("DATABASE_URL")) and "sqlite" not in os.getenv("DATABASE_URL", "")
pytestmark = pytest.mark.skipif(
    not (REQUIRES_OPENAI and REQUIRES_DATABASE),
    reason="Set OPENAI_API_KEY and DATABASE_URL for a full integration test against the real database.",
)


def _parse_sse(body: str) -> List[Dict[str, str]]:
    events: List[Dict[str, str]] = []
    current: Dict[str, str] = {}
    for line in body.splitlines():
        line = line.strip()
        if not line:
            if current:
                events.append(current)
                current = {}
            continue
        if line.startswith("event:"):
            current["event"] = line[len("event:") :].strip()
        elif line.startswith("data:"):
            data_value = line[len("data:") :].strip()
            if "data" in current:
                current["data"] += f"\n{data_value}"
            else:
                current["data"] = data_value
    if current:
        events.append(current)
    return events


@pytest.mark.asyncio
async def test_chat_flow_streams_and_persists():
    async with AsyncSessionMaker() as session:
        await session.execute(sa.text("TRUNCATE TABLE chats RESTART IDENTITY CASCADE"))
        await session.commit()

    transport = ASGITransport(app=app)
    async with AsyncClient(base_url="http://testserver", transport=transport) as client:
        first_response = await client.post("/api/v1/chat", json={"prompt": "ping pong"})
        assert first_response.status_code == 200
        first_events = _parse_sse(first_response.text)

        chat_id_events = [evt for evt in first_events if evt.get("event") == "chat_id"]
        assert chat_id_events, "chat_id event missing"
        chat_id = chat_id_events[0]["data"]
        assert chat_id, "chat_id data missing"

        assert any(evt.get("event") == "token" for evt in first_events)
        assert any(evt.get("event") == "end" for evt in first_events)

        second_response = await client.post(
            "/api/v1/chat",
            json={"prompt": "how are you?", "chat_id": chat_id},
        )
        assert second_response.status_code == 200
        second_events = _parse_sse(second_response.text)
        chat_id_events_second = [evt for evt in second_events if evt.get("event") == "chat_id"]
        assert chat_id_events_second and chat_id_events_second[0]["data"] == chat_id
        assert any(evt.get("event") == "token" for evt in second_events)
        assert any(evt.get("event") == "end" for evt in second_events)

    async with AsyncSessionMaker() as session:
        result = await session.execute(sa.select(Chat))
        chats = result.scalars().all()

    assert len(chats) == 1
    messages = chats[0].messages
    assert len(messages) >= 4  # user + assistant twice
    assert messages[0]["content"] == "ping pong"
    assert messages[0]["role"] == "user"
    assert messages[1]["role"] == "assistant"
    assert messages[2]["role"] == "user"
    assert messages[2]["content"] == "how are you?"
    assert messages[-1]["role"] == "assistant"
