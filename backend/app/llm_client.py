from pathlib import Path

def _load_agent_rules(max_chars: int = 2000) -> str:
    rules_path = Path(__file__).resolve().parents[2] / "AGENT_RULES.md"
    try:
        return rules_path.read_text(encoding="utf-8")[:max_chars]
    except OSError:
        return ""

import json
import os
import httpx

GEMINI_API_KEY = os.getenv("LLMAPIKEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")


async def call_gemini(prompt: str) -> dict:
    """يرسل الطلب إلى Gemini API الرسمي ويعيد استجابة JSON منظمة."""
    if not GEMINI_API_KEY:
        raise ValueError("متغير البيئة LLMAPIKEY غير موجود أو فارغ.")

    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"{GEMINI_MODEL}:generateContent"
    )

    system_instruction = (
        "أنت وكيل ذكي اسمه مُرشد خاص بمشروع صدى للبصريات والسمعيات."
        " يجب أن يكون ردك بصيغة JSON فقط بدون أي نص إضافي أو علامات ```،"
        " ويحتوي على المفاتيح: "
        '{"intent": "...", "action_type": "read|write|external", '
        '"requires_approval": true/false, "summary": "...", "payload": {}}.'
    )
    _rules = _load_agent_rules()
    if _rules:
        system_instruction = f"{system_instruction}\n\n[AGENT_RULES]\n{_rules}"

    body = {
        "systemInstruction": {"parts": [{"text": system_instruction}]},
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseMimeType": "application/json",
            "temperature": 0.2,
        },
    }

    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": GEMINI_API_KEY,
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(url, headers=headers, json=body)
        response.raise_for_status()
        data = response.json()

    text_output = (
        data.get("candidates", [{}])[0]
        .get("content", {})
        .get("parts", [{}])[0]
        .get("text", "{}")
    )

    try:
        return json.loads(text_output)
    except json.JSONDecodeError as exc:
        raise ValueError(f"فشل تحليل استجابة Gemini كـ JSON: {exc}") from exc
