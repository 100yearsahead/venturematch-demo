
"""
llm_extract.py

Optional local LLM extraction layer.

Why this exists:

The deterministic extractor in extractor.py is reliable and easy to test,
but it is basic.

A local open-source model can help extract more nuanced fields from pitchbooks.

Important architecture idea:
    The rest of the app does not depend on the LLM.
    If the LLM fails, we fall back to the deterministic extractor.

That makes the system more reliable.
"""

import json
import os
from typing import Optional

import requests

from src.schemas import FounderProfile
from src.extractor import extract_founder_profile


# This is a JSON schema for the local model output.
# It helps force the model to return structured data instead of paragraphs.
FOUNDER_JSON_SCHEMA = {
    "type": "object",
    "properties": {
        "company_name": {"type": ["string", "null"]},
        "stage": {"type": "string"},
        "sector_tags": {"type": "array", "items": {"type": "string"}},
        "sector_vector": {"type": "object", "additionalProperties": {"type": "integer"}},
        "raise_amount_usd_k": {"type": ["number", "null"]},
        "geography": {"type": "string"},
        "revenue": {"type": "string"},
        "arr_usd_k": {"type": ["number", "null"]},
        "description": {"type": "string"},
        "business_model": {"type": "array", "items": {"type": "string"}},
        "traction_signals": {"type": "array", "items": {"type": "string"}},
        "risk_flags": {"type": "array", "items": {"type": "string"}},
        "founder_signals": {"type": "array", "items": {"type": "string"}},
        "human_in_loop_relevance": {"type": "boolean"},
    },
    "required": [
        "stage",
        "sector_tags",
        "sector_vector",
        "raise_amount_usd_k",
        "geography",
        "revenue",
        "arr_usd_k",
        "description",
        "business_model",
        "traction_signals",
        "risk_flags",
        "founder_signals",
        "human_in_loop_relevance",
    ],
}


def ollama_extract_founder_profile(text: str) -> Optional[FounderProfile]:
    """
    Try to extract a FounderProfile with a local Ollama model.

    This is optional.

    To use it:
        1. Install Ollama.
        2. Pull a model:
             ollama pull qwen2.5:7b-instruct
        3. Set:
             USE_OLLAMA=true
             OLLAMA_MODEL=qwen2.5:7b-instruct

    If anything fails, this function returns None.
    """
    base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    model = os.getenv("OLLAMA_MODEL", "qwen2.5:7b-instruct")

    system_prompt = (
        "You are a venture analyst. Extract structured startup data from the pitchbook text. "
        "Return only valid JSON. Do not invent unknown values."
    )

    user_prompt = f"Pitchbook text:\n{text}"

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "stream": False,
        "format": FOUNDER_JSON_SCHEMA,
    }

    try:
        response = requests.post(f"{base_url}/api/chat", json=payload, timeout=45)
        response.raise_for_status()

        content = response.json()["message"]["content"]
        data = json.loads(content)

        # Pydantic validates the model output.
        # This catches missing fields or wrong types.
        return FounderProfile.model_validate(data)

    except Exception:
        # We intentionally hide the detailed error here.
        # In production, log it securely.
        return None


def extract_with_optional_ollama(text: str) -> FounderProfile:
    """
    Main extraction function used by the app.

    Logic:
        - If USE_OLLAMA=true, try local LLM extraction.
        - If it fails or is disabled, use deterministic extraction.

    This means the app still works without any model running.
    """
    use_ollama = os.getenv("USE_OLLAMA", "false").lower() == "true"

    if use_ollama:
        parsed = ollama_extract_founder_profile(text)
        if parsed is not None:
            return parsed

    return extract_founder_profile(text)
