import json
import os

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

LLM_GATEWAY_URL = os.getenv("LLM_GATEWAY_URL", "http://llm-gateway:4000")
DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "default")

app = FastAPI(title="mediahouse-gateway", version="0.1.0")


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8000)
    model: str | None = None
    # CPU inference on a small model: uncapped generations can run for minutes.
    max_tokens: int = Field(default=256, ge=1, le=1024)


@app.get("/healthz")
async def healthz() -> dict:
    return {"ok": True}


@app.get("/readyz")
async def readyz() -> dict:
    async with httpx.AsyncClient(timeout=5) as client:
        try:
            r = await client.get(f"{LLM_GATEWAY_URL}/health/readiness")
            r.raise_for_status()
        except httpx.HTTPError as exc:
            raise HTTPException(status_code=503, detail=f"llm-gateway not ready: {exc}") from exc
    return {"ok": True}


@app.post("/v1/chat")
async def chat(req: ChatRequest) -> StreamingResponse:
    payload = {
        "model": req.model or DEFAULT_MODEL,
        "messages": [{"role": "user", "content": req.message}],
        "stream": True,
        "max_tokens": req.max_tokens,
    }

    async def stream():
        async with httpx.AsyncClient(timeout=httpx.Timeout(5, read=None)) as client:
            async with client.stream(
                "POST", f"{LLM_GATEWAY_URL}/v1/chat/completions", json=payload
            ) as upstream:
                if upstream.status_code != 200:
                    body = (await upstream.aread()).decode(errors="replace")[:500]
                    yield f"data: {json.dumps({'error': body, 'status': upstream.status_code})}\n\n"
                    return
                async for line in upstream.aiter_lines():
                    if not line.startswith("data: "):
                        continue
                    data = line[len("data: "):]
                    if data == "[DONE]":
                        yield "data: [DONE]\n\n"
                        return
                    try:
                        token = json.loads(data)["choices"][0]["delta"].get("content") or ""
                    except (json.JSONDecodeError, KeyError, IndexError):
                        continue
                    if token:
                        yield f"data: {json.dumps({'token': token})}\n\n"

    return StreamingResponse(stream(), media_type="text/event-stream")
