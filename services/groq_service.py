from __future__ import annotations

import json
from io import BytesIO
from typing import Any

from groq import Groq

from config.settings import GROQ_API_KEY, GROQ_MODEL, GROQ_TRANSCRIPTION_MODEL


class GroqConfigurationError(RuntimeError):
    pass


class GroqResponseError(RuntimeError):
    pass


def _client() -> Groq:
    if not GROQ_API_KEY:
        raise GroqConfigurationError(
            "The Groq API key is missing. Add GROQ_API_KEY to .env or Streamlit secrets."
        )
    return Groq(api_key=GROQ_API_KEY)


def chat_json(
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.2,
) -> dict[str, Any]:
    response = _client().chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=temperature,
        response_format={"type": "json_object"},
        timeout=45,
    )
    content = response.choices[0].message.content
    try:
        return json.loads(content)
    except json.JSONDecodeError as exc:
        raise GroqResponseError("Groq returned malformed JSON.") from exc


def transcribe_audio(audio_bytes: bytes, filename: str = "answer.wav") -> str:
    if not GROQ_API_KEY:
        raise GroqConfigurationError(
            "The Groq API key is missing. Add GROQ_API_KEY to configure speech transcription."
        )
    client = _client()
    result = client.audio.transcriptions.create(
        model=GROQ_TRANSCRIPTION_MODEL,
        file=(filename, BytesIO(audio_bytes), "audio/wav"),
        response_format="json",
    )
    return (result.text or "").strip()
