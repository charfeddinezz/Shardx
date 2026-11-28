"""عميل النموذج المحلي (ollama) — اختياري؛ البوت يعمل بدونه بالقواعد المحلية."""
from __future__ import annotations

import json
from typing import Any, Optional

import httpx

OLLAMA = "http://127.0.0.1:11434"


def available() -> bool:
    try:
        r = httpx.get(f"{OLLAMA}/api/tags", timeout=2.0)
        return r.status_code == 200
    except Exception:
        return False


def models() -> list[str]:
    try:
        r = httpx.get(f"{OLLAMA}/api/tags", timeout=2.0)
        return [m.get("name", "") for m in r.json().get("models", [])]
    except Exception:
        return []


def refine(
    text: str,
    intent: str,
    steps: list[dict],
    vars_: dict[str, Any],
    model: Optional[str] = None,
) -> dict[str, Any] | None:
    """يطلب من النموذج المحلي تحسين نية المستخدم إلى مخطط كتل JSON؛ يرجع None عند الفشل."""
    if not available():
        return None
    model = model or "qwen2.5:0.5b"
    system = (
        "أنت مولد مشروعات أتمتة لـ ShardBrowser. أجب بصيغة JSON صالحة فقط، ولا تضف أي نص خارج JSON. "
        "أنواع الكتل المسموحة: navigate, input, click, wait, screenshot, read, assert, setVar, getVar, if, foreachProfile, httpRequest, stop. "
        "المخرج المطلوب: {\"intent\": str, \"steps\": [{\"kind\": str, \"label\": str, \"params\": {}}], \"vars\": {}}. "
        "모든 القيم النصية بين قوسين مزدوجة {{var}} تُستبدل من المتغيرات."
    )
    user = (
        f"طلب المستخدم: {text}\n"
        f"النية المكتشفة بالقواعد: {intent}\n"
        f"المتغيرات الأولية: {json.dumps(vars_, ensure_ascii=False)}\n"
        "أخرج مخططاً كاملاً للكتل بتنسيق JSON فقط."
    )
    try:
        r = httpx.post(
            f"{OLLAMA}/api/generate",
            json={"model": model, "prompt": system + "\n" + user, "stream": False, "format": "json"},
            timeout=60.0,
        )
        raw = r.json().get("response", "{}")
        data = json.loads(raw)
        if isinstance(data, dict) and "steps" in data:
            return data
    except Exception:
        pass
    return None
