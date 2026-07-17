import json

import httpx
import pytest
import respx

from app.main import LLM_GATEWAY_URL, app


@pytest.fixture
async def client():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


async def test_healthz(client):
    r = await client.get("/healthz")
    assert r.status_code == 200
    assert r.json() == {"ok": True}


async def test_chat_rejects_empty_message(client):
    r = await client.post("/v1/chat", json={"message": ""})
    assert r.status_code == 422


@respx.mock
async def test_chat_streams_tokens(client):
    sse_body = (
        b'data: {"choices":[{"delta":{"content":"Hello"}}]}\n\n'
        b'data: {"choices":[{"delta":{"content":" world"}}]}\n\n'
        b"data: [DONE]\n\n"
    )
    respx.post(f"{LLM_GATEWAY_URL}/v1/chat/completions").mock(
        return_value=httpx.Response(200, content=sse_body)
    )
    r = await client.post("/v1/chat", json={"message": "hi"})
    assert r.status_code == 200
    lines = [l for l in r.text.splitlines() if l.startswith("data: ")]
    tokens = [
        json.loads(l[6:]).get("token")
        for l in lines
        if l != "data: [DONE]"
    ]
    assert tokens == ["Hello", " world"]
    assert lines[-1] == "data: [DONE]"
