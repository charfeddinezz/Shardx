"""واجهة البوت: دردشة محلية تولد مشروعات أتمتة شاملة لـ ShardBrowser."""
from __future__ import annotations

import json
import uuid
from pathlib import Path
from typing import Any, Optional

from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

from bot import generator, ollama_client

BASE = Path(__file__).resolve().parent.parent
UI = BASE / "ui" / "chat.html"
GEN_DIR = BASE / "generated"
GEN_DIR.mkdir(exist_ok=True)

app = FastAPI(title="ShardBrowser automation-bot (local, no external AI)")


class ChatIn(BaseModel):
    message: str
    model: Optional[str] = None


@app.get("/health")
async def health() -> dict[str, Any]:
    return {"ok": True, "ollama": ollama_client.available(), "models": ollama_client.models()}


@app.get("/intents")
async def intents() -> dict[str, Any]:
    return {"intents": generator.INTENTS}


@app.get("/")
async def ui() -> FileResponse:
    return FileResponse(str(UI))


@app.get("/generated/{pid}.json")
async def get_project(pid: str):
    p = GEN_DIR / f"{pid}.json"
    if not p.exists():
        return JSONResponse({"error": "not found"}, status_code=404)
    return FileResponse(p, media_type="application/json")


@app.post("/chat")
async def chat(inp: ChatIn) -> dict[str, Any]:
    text = (inp.message or "").strip()
    if not text:
        return JSONResponse(
            {
                "reply": "أرسل طلباً بلغة طبيعية، مثال: \"سجل دخول إلى site.com ثم التقط صورة للشاشة\"",
                "project": None,
            }
        )

    intent, steps, vars_ = generator.detect_intent(text)

    refined: Optional[dict[str, Any]] = None
    if ollama_client.available():
        refined = ollama_client.refine(text, intent, steps, vars_, model=inp.model)

    if refined:
        intent = refined.get("intent", intent)
        steps = refined.get("steps", steps) or steps
        vars_ = refined.get("vars", vars_) or vars_

    project = generator.build_project(intent, steps, vars_)
    pid = uuid.uuid4().hex[:8]
    (GEN_DIR / f"{pid}.json").write_text(
        json.dumps(project, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    reply = generator.human_reply(intent, vars_)
    return {
        "reply": reply,
        "id": pid,
        "intent": intent,
        "project": project,
        "python": generator.python_code(intent, steps, vars_),
        "node": generator.node_code(intent, steps, vars_),
        "wasm": generator.wasm_skeleton(),
        "files": {"json": f"/generated/{pid}.json"},
    }
