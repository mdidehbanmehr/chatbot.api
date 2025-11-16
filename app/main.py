from __future__ import annotations

from fastapi import FastAPI

from app.controllers import chat_controller

app = FastAPI(title="Epiminds Chat API")
app.include_router(chat_controller.router)


@app.get("/health", tags=["health"])
async def health() -> dict[str, str]:
    return {"status": "ok"}
