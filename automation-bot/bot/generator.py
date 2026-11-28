"""مولد مشروعات الأتمتة بقوالب محلية (بدون أي ذكاء خارجي)."""
from __future__ import annotations

import os
import uuid
from typing import Any, Dict, List, Tuple

INTENTS: List[str] = [
    "login", "scrape", "pagination", "apiwalk", "formfill", "fingerprint", "proxycheck", "custom",
]

BLOCK_ID = 0


def _next_id() -> str:
    global BLOCK_ID
    BLOCK_ID += 1
    return f"b{BLOCK_ID:03d}"


def _block(kind: str, label: str, params: Dict[str, Any], next_id: str | None = None) -> Dict[str, Any]:
    return {
        "id": _next_id(),
        "kind": kind,
        "label": label,
        "params": params,
        "next": next_id,
        "onError": "stop",
    }


def _chain(blocks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    for i, blk in enumerate(blocks):
        blk["next"] = blocks[i + 1]["id"] if i + 1 < len(blocks) else None
    return blocks


def detect_intent(text: str) -> Tuple[str, List[Dict[str, Any]], Dict[str, Any]]:
    """كشف النية بقوالب محلية دون نموذج لغوي."""
    t = text.lower()
    vars_: Dict[str, Any] = {}

    def url_of() -> str:
        m = __import__("re").search(r"https?://[^\s]+", text)
        return m.group(0) if m else "https://example.com"

    url = url_of()

    if any(k in t for k in ["تسجيل دخول", "تسجيل", "sign in", "login", "تسجيل الخروج"]):
        vars_["url"] = url
        vars_["user"] = os.getenv("SHX_USER", "user")
        vars_["pass"] = os.getenv("SHX_PASS", "pass")
        blocks = _chain([
            _block("navigate", "افتح صفحة الدخول", {"url": vars_["url"]}),
            _block("input", "أدخل اسم المستخدم", {"selector": 'input[name="username"],input[type="email"]', "into": "{{user}}"}),
            _block("input", "أدخل كلمة المرور", {"selector": 'input[name="password"],input[type="password"]', "into": "{{pass}}", "secret": True}),
            _block("click", "اضغط زر الدخول", {"selector": 'button[type="submit"],input[type="submit"]'}),
            _block("wait", "انتظر تحميل لوحة التحكم", {"selector": ".dashboard, h1, .welcome", "ms": 5000}),
            _block("screenshot", "التقط صورةلresultado", {"path": "login-result.png"}),
        ])
        return "login", blocks, vars_

    if any(k in t for k in ["بصمة", "fingerprint", "browserleaks", "تحقق من البصمة"]):
        vars_["url"] = "https://browserleaks.com/quic"
        blocks = _chain([
            _block("navigate", "افتح صفحة فحص البصمة", {"url": vars_["url"]}),
            _block("wait", "انتظر تحميل الفحوصات", {"ms": 8000}),
            _block("read", "اقرأ نتيجة QUIC", {"selector": "#quic, .quic", "into": "quic"}),
            _block("read", "اقرأ نتيجة WebRTC", {"selector": "#webrtc, .webrtc", "into": "webrtc"}),
            _block("screenshot", "التقط صورة للبصمة", {"path": "fingerprint.png"}),
            _block("assert", "تأكد من إخفاء IP الحقيقي", {"condition": "webrtc != 'direct'"}),
        ])
        return "fingerprint", blocks, vars_

    if any(k in t for k in ["بروكسي", "proxy", "فحص البروكسي", "QUIC", "UDP"]):
        vars_["proxy"] = os.getenv("SHX_PROXY", "")
        blocks = [
            _block("httpRequest", "افحص البروكسي عبر API محلي", {"url": "http://127.0.0.1:40325/proxies", "method": "GET"}),
            _block("setVar", "احفظ حالة البروكسي", {"key": "proxy_ok", "into": "response.ok"}),
        ]
        return "proxycheck", blocks, vars_

    if any(k in t for k in ["نموذج", "formfill", "تسجيل حساب", "أدخل بيانات", "أرسل النموذج"]):
        vars_["url"] = url
        blocks = _chain([
            _block("navigate", "افتح صفحة النموذج", {"url": vars_["url"]}),
            _block("input", "أدخل الاسم", {"selector": 'input[name="name"]', "into": "{{name}}"}),
            _block("input", "أدخل البريد", {"selector": 'input[name="email"]', "into": "{{email}}"}),
            _block("click", "أرسل النموذج", {"selector": 'button[type="submit"]'}),
            _block("wait", "انتظر تأكيد الإرسال", {"selector": ".success, .thank-you", "ms": 5000}),
        ])
        return "formfill", blocks, vars_

    if any(k in t for k in ["ت páginate", "صفحات", "pagination", "التالية", "التالي", "جميع الصفحات"]):
        vars_["url"] = url
        vars_["itemSelector"] = ".item, .product, article"
        vars_["nextSelector"] = 'a[rel="next"], .next, a:contains("التالي")'
        vars_["maxPages"] = 5
        blocks = _chain([
            _block("navigate", "افتح الصفحة الأولى", {"url": vars_["url"]}),
            _block("foreachProfile", "كرّر على كل صفحة", {"max": "{{maxPages}}", "itemSelector": "{{itemSelector}}", "nextSelector": "{{nextSelector}}", "into": "pageItems"}),
            _block("read", "اقرأ بيانات الصفحة", {"selector": "{{itemSelector}}", "into": "items"}),
            _block("screenshot", "التقط صورة للنتائج", {"path": "pagination.png"}),
        ])
        return "pagination", blocks, vars_

    if any(k in t for k in ["واجهة برمجية", "api", "apiwalk", "مشي على API", "ت页面 API"]):
        vars_["url"] = url
        vars_["pageParam"] = "page"
        vars_["maxPages"] = 10
        blocks = _chain([
            _block("httpRequest", "اطلب صفحة البيانات", {"url": "{{url}}?{{pageParam}}=1", "method": "GET", "into": "page1"}),
            _block("foreachProfile", "كرّر على الصفحات", {"max": "{{maxPages}}", "into": "pages"}),
            _block("read", "اقرأ الاستجابات", {"selector": "body", "into": "responses"}),
        ])
        return "apiwalk", blocks, vars_

    if any(k in t for k in ["صورة", "screenshot", "التقط صورة", "لقطات"]):
        vars_["url"] = url
        blocks = _chain([
            _block("navigate", "افتح الهدف", {"url": vars_["url"]}),
            _block("wait", "انتظر التحميل", {"ms": 4000}),
            _block("screenshot", "التقط الصورة", {"path": "target.png"}),
        ])
        return "scrape", blocks, vars_

    # مخصص: كتلة فارغة يملأها المشغل
    blocks = [_block("navigate", "افتح الهدف", {"url": url})]
    return "custom", blocks, vars_


def os_env_or(key: str, default: str) -> str:
    import os
    return os.getenv(key, default)


def human_reply(intent: str, vars_: Dict[str, Any]) -> str:
    name = vars_.get("url", "الهدف")
    msgs = {
        "login": f"تم إنشاء سيناريو تسجيل دخول إلى {name}: فتح الصفحة، إدخال البيانات، إرسال النموذج، والتقاط صورة للنتيجة.",
        "fingerprint": f"تم إنشاء سيناريو فحص البصمة على {name}: قراءة حالة QUIC و WebRTC والتأكد من إخفاء IP الحقيقي.",
        "proxycheck": "تم إنشاء سيناريو فحص البروكسي: استعلام API محلي عن حالة البروكسيات وتخزين النتيجة.",
        "formfill": f"تم إنشاء سيناريو ملء نموذج وإرساله على {name} مع انتظار تأكيد الإرسال.",
        "pagination": f"تم إنشاء سيناريو مشي على صفحات {name} حتى {vars_.get('maxPages', 5)} صفحة وقراءة بيانات كل صفحة.",
        "apiwalk": f"تم إنشاء سيناريو مشي على واجهة برمجية {name} مع التصفح التلقائي للصفحات.",
        "scrape": f"تم إنشاء سيناريو التقاط صورة من {name} بعد تحميل الصفحة.",
        "custom": "تم إنشاء سيناريو مخصص يبدأ بفتح الهدف؛ أضف الخطوات المتبقية من قسم Automation.",
    }
    return msgs.get(intent, "تم إنشاء سيناريو أتمتة مبدئي.")


def build_project(intent: str, steps: List[Dict[str, Any]], vars_: Dict[str, Any]) -> Dict[str, Any]:
    norm: List[Dict[str, Any]] = []
    for s in steps:
        s = dict(s)
        s.setdefault("id", _next_id())
        s.setdefault("kind", "navigate")
        s.setdefault("label", "خطوة")
        s.setdefault("params", {})
        s.setdefault("onError", "stop")
        norm.append(s)
    for i, blk in enumerate(norm):
        blk["next"] = norm[i + 1]["id"] if i + 1 < len(norm) else None
    entry = norm[0]["id"] if norm else None
    secrets = [p for s in norm for p in (s.get("params", {}).values() if isinstance(s.get("params"), dict) else []) if isinstance(p, str) and p.startswith("{{") and any(k in p for k in ["pass", "token", "secret", "key"])]
    return {
        "name": f"generated-{uuid.uuid4().hex[:6]}",
        "version": "1",
        "description": human_reply(intent, vars_),
        "type": "automation-project",
        "intent": intent,
        "vars": vars_,
        "secretsNeeded": sorted(set(secrets)),
        "entry": entry,
        "blocks": norm,
        "engines": ["launcher", "sdk-python", "sdk-node", "wasm-module"],
    }


def python_code(intent: str, steps: List[Dict[str, Any]], vars_: Dict[str, Any]) -> str:
    url = vars_.get("url", "https://example.com")
    proxy = vars_.get("proxy")
    lines = [
        "import asyncio, os",
        "from shardx import ShardX",
        "",
        "async def main():",
        f'    sdk = ShardX()',
        f'    profile = sdk.create_profile({vars_.get("template", "win-rtx4060")!r})',
        f'    async with sdk.session(profile, proxy={proxy!r}, headless=True, extra_args=["--no-sandbox", "--disable-dev-shm-usage"]) as browser:',
        "        page = await browser.contexts[0].new_page()",
        f'        await page.goto({url!r}, timeout=60000)',
        "        await page.screenshot(path=\"generated.png\")",
        '        print(await page.title())',
        "",
        "asyncio.run(main())",
    ]
    return "\n".join(lines)


def node_code(intent: str, steps: List[Dict[str, Any]], vars_: Dict[str, Any]) -> str:
    url = vars_.get("url", "https://example.com")
    proxy = vars_.get("proxy")
    lines = [
        "import { ShardX } from '@proxyshard/shardx';",
        "",
        "async function main() {",
        "    const sdk = new ShardX();",
        f"    const profile = await sdk.createProfile({vars_.get('template', 'win-rtx4060')!r});",
        f"    const {{ browser, close }} = await sdk.session(profile, {{ proxy: {proxy!r}, headless: true, extraArgs: ['--no-sandbox', '--disable-dev-shm-usage'] }});",
        "    try {",
        "        const ctx = browser.contexts()[0];",
        "        const page = await ctx.newPage();",
        f"        await page.goto({url!r}, {{ timeout: 60000 }});",
        "        await page.screenshot({ path: 'generated.png' });",
        "        console.log(await page.title());",
        "    } finally {",
        "        await close();",
        "    }",
        "}",
        "main().catch(e => { console.error(e); process.exit(1); });",
    ]
    return "\n".join(lines)


def wasm_skeleton() -> str:
    return r'''use wasm_bindgen::prelude::*;
use serde_json::Value;

#[wasm_bindgen]
pub fn blocks() -> JsValue {
    let blocks: Vec<Value> = serde_json::from_str(r#"[
      {"kind":"navigate","label":"افتح الهدف","params":{"url":"{{url}}"}},
      {"kind":"screenshot","label":"التقط الصورة","params":{"path":"wasm-result.png"}}
    ]"#).unwrap();
    serde_json::to_value(&blocks).unwrap()
}

#[wasm_bindgen]
pub fn step(ptr: i32, len: i32) -> i64 {
    // 매개변수マスケ:aksead demande un action à l'hôte via do_action puis retourne le résultat
    0
}
'''
