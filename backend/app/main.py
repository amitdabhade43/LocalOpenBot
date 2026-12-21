import json
import os
import uuid
from typing import Any, AsyncIterator

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

load_dotenv()
BASE_URL = os.getenv("LLM_BASE_URL", "http://127.0.0.1:52072/v1").rstrip("/")
MODEL = os.getenv("LLM_MODEL", "local-coder")
API_KEY = os.getenv("LLM_API_KEY", "local-only")
TIMEOUT = float(os.getenv("LLM_TIMEOUT_SECONDS", "180"))

app = FastAPI(title="LocalOpenBot Agent Runtime", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"], allow_credentials=False, allow_methods=["GET", "POST"], allow_headers=["Content-Type"])

class Message(BaseModel):
    role: str = Field(pattern="^(system|user|assistant)$")
    content: str = Field(min_length=1, max_length=50000)

class ChatRequest(BaseModel):
    messages: list[Message] = Field(min_length=1, max_length=100)

def event(name: str, **payload: Any) -> str:
    return "data: " + json.dumps({"type": name, **payload}, ensure_ascii=False) + "\n\n"

async def completion(messages: list[dict[str, str]]) -> AsyncIterator[str]:
    run_id, message_id = str(uuid.uuid4()), str(uuid.uuid4())
    yield event("RUN_STARTED", threadId="local-thread", runId=run_id)
    yield event("TEXT_MESSAGE_START", messageId=message_id, role="assistant")
    try:
        async with httpx.AsyncClient(timeout=TIMEOUT) as client:
            async with client.stream("POST", f"{BASE_URL}/chat/completions", headers={"Authorization": f"Bearer {API_KEY}"}, json={"model": MODEL, "messages": messages, "stream": True, "temperature": 0.2}) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if not line.startswith("data:"):
                        continue
                    raw = line[5:].strip()
                    if raw == "[DONE]":
                        break
                    try:
                        delta = json.loads(raw).get("choices", [{}])[0].get("delta", {}).get("content")
                        if isinstance(delta, str) and delta:
                            yield event("TEXT_MESSAGE_CONTENT", messageId=message_id, delta=delta)
                    except (ValueError, IndexError, AttributeError):
                        continue
    except httpx.HTTPStatusError as exc:
        yield event("RUN_ERROR", message=f"Local model server returned HTTP {exc.response.status_code}.")
    except httpx.HTTPError as exc:
        yield event("RUN_ERROR", message=f"Could not reach local model endpoint: {type(exc).__name__}.")
    yield event("TEXT_MESSAGE_END", messageId=message_id)
    yield event("RUN_FINISHED", threadId="local-thread", runId=run_id)

@app.get("/health")
async def health():
    return {"status": "ok", "provider": "openai-compatible", "model": MODEL, "base_url": BASE_URL}

@app.post("/agui")
async def agui(request: ChatRequest):
    return StreamingResponse(completion([m.model_dump() for m in request.messages]), media_type="text/event-stream", headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})
