"""English Coach V1 - FastAPI backend.

Serves index.html and proxies chat requests to the OpenAI API.
The API key stays on the server; the browser never sees it.
"""

import os
from pathlib import Path
from typing import List, Literal

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_MODEL = "gpt-4o-mini"
MAX_HISTORY = 12          # previous messages sent to the AI
MAX_CHARS = 4000          # per-message character limit
MAX_INSTRUCTIONS = 4000

SYSTEM_PROMPT = (
    "You are a friendly English speaking coach. Converse naturally, gently correct "
    "important mistakes, adapt difficulty, practice international client communication. "
    "Explain in Bengali when asked. Avoid rigid lessons. Owner preferences: "
)

app = FastAPI(title="English Coach", version="1.0")


class HistoryItem(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    message: str = Field(..., description="Current user message")
    instructions: str = ""
    history: List[HistoryItem] = []


class ChatResponse(BaseModel):
    reply: str


def build_messages(req: ChatRequest) -> list:
    """System prompt + owner preferences, last 12 messages, current message."""
    system = SYSTEM_PROMPT + (req.instructions.strip()[:MAX_INSTRUCTIONS] or "none")
    messages = [{"role": "system", "content": system}]
    for item in req.history[-MAX_HISTORY:]:
        text = item.content.strip()
        if text:
            messages.append({"role": item.role, "content": text[:MAX_CHARS]})
    messages.append({"role": "user", "content": req.message.strip()[:MAX_CHARS]})
    return messages


@app.get("/")
def index():
    return FileResponse(BASE_DIR / "index.html")


@app.get("/health")
def health():
    return {"ok": True, "key_set": bool(os.getenv("OPENAI_API_KEY"))}


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    if not req.message.strip():
        raise HTTPException(status_code=400, detail="Message is empty.")

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise HTTPException(status_code=503, detail="Set OPENAI_API_KEY in Secrets first.")

    model = os.getenv("AI_MODEL") or DEFAULT_MODEL

    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key, timeout=60)
        completion = client.chat.completions.create(
            model=model,
            messages=build_messages(req),
            temperature=0.7,
        )
        reply = (completion.choices[0].message.content or "").strip()
    except Exception as exc:  # auth, billing, bad model, network...
        print(f"[chat] OpenAI error ({type(exc).__name__}): {exc}")
        raise HTTPException(
            status_code=502,
            detail="AI request failed. Check API access, model and billing.",
        )

    if not reply:
        raise HTTPException(
            status_code=502,
            detail="AI request failed. Check API access, model and billing.",
        )
    return ChatResponse(reply=reply)
