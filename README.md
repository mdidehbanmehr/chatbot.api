# Epiminds Chat API

LLM-powered chat backend built with FastAPI, PostgreSQL, LangChain, and uv for package management.

## Requirements

- Python 3.11+
- [uv](https://github.com/astral-sh/uv)
- Running PostgreSQL instance (default connection: `postgresql://postgres:postgres@localhost:5432/epiminds`)
- OpenAI-compatible API key with access to the `gpt-4o-mini` model

## Getting started

1. **Create & activate virtual environment**

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. **Install dependencies**

   ```bash
   uv sync
   ```

3. **Set environment variables**

   ```bash
   cp .env.example .env  # customize as needed
   ```

   `.env` values:

   ```env
   DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/epiminds
   OPENAI_API_KEY=sk-your-key
   OPENAI_MODEL=gpt-4o-mini
   ```

4. **Run database migrations**

   ```bash
   uv run alembic upgrade head
   ```

5. **Start the API**

   ```bash
   uv run uvicorn app.main:app --reload
   ```

   The chat endpoint streams Server-Sent Events from `POST /api/v1/chat`.

### Run everything with Docker Compose

1. Copy your `.env` file (or at least `OPENAI_API_KEY`) so Compose can reuse it:

   ```bash
   cp .env.example .env  # ensure OPENAI_API_KEY is populated
   ```

2. Start the API + Postgres stack:

   ```bash
   docker compose up --build
   ```

   - API is exposed at `http://localhost:8000`.
   - Database is reachable at `postgresql://postgres:postgres@localhost:5432/epiminds`.
   - Logs from both services stream in the terminal; press `Ctrl+C` to stop.

3. Apply migrations inside the running API container (first time only):

   ```bash
   docker compose exec api uv run alembic upgrade head
   ```

4. To stop and remove containers/volumes:

   ```bash
   docker compose down
   ```

## Chat endpoint

Request:

```http
POST /api/v1/chat
Content-Type: application/json

{
  "prompt": "Hello!",
  "chat_id": "optional-existing-uuid"
}
```

- Provide `chat_id` to continue a conversation; omit it to create a new chat.
- Response is streamed using SSE.
  - `chat_id` event arrives first.
  - `token` events stream the model output.
  - `end` event signals completion.

## Testing

Run the integration test suite (requires a reachable PostgreSQL instance matching `DATABASE_URL` and a valid `OPENAI_API_KEY` so the real LLM is called):

```bash
python -m pytest tests/test_chat_integration.py
```
The test invokes `POST /api/v1/chat` end-to-end, streams the response, and verifies that the conversation is persisted in the connected database.
