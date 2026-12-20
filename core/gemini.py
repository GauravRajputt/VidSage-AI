"""Gemini REST client. No automatic retries or model fallback."""
import os
from pathlib import Path

import httpx
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")
MODEL = "gemini-3.1-flash-lite"


def api_key():
    key = (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or "").strip()
    if not key:
        raise RuntimeError("Set GEMINI_API_KEY in your project's .env file.")
    return key


def generate(instruction, text, limit, schema=None):
    config = {"maxOutputTokens": limit, "thinkingConfig": {"thinkingLevel": "minimal"}}
    if schema:
        config.update(responseMimeType="application/json", responseSchema=schema)
    payload = {
        "systemInstruction": {"parts": [{"text": instruction}]},
        "contents": [{"role": "user", "parts": [{"text": text}]}],
        "generationConfig": config,
    }
    try:
        response = httpx.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",
            headers={"x-goog-api-key": api_key()}, json=payload, timeout=90,
        )
    except httpx.HTTPError:
        raise RuntimeError("Could not reach Gemini. Check your network.") from None
    if response.is_error:
        reason = {
            400: "Check the API key and request settings.",
            401: "Check your Gemini key.",
            403: "Check project access and key restrictions.",
            404: "Check model availability in Google AI Studio.",
            429: "Quota or rate limit reached. Check Google AI Studio before retrying.",
        }.get(response.status_code, "Check Google AI Studio service status.")
        raise RuntimeError(f"Gemini HTTP {response.status_code}. {reason}")
    candidates = response.json().get("candidates") or []
    if not candidates or candidates[0].get("finishReason") != "STOP":
        raise RuntimeError("Gemini returned no complete answer. Check safety and output limits.")
    parts = candidates[0].get("content", {}).get("parts", [])
    answer = "".join(p.get("text", "") for p in parts if not p.get("thought")).strip()
    if not answer:
        raise RuntimeError("Gemini returned empty text.")
    return answer
