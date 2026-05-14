"""Parse JSON returned by LLMs (markdown fences, extra prose, minor glitches)."""
from __future__ import annotations

import json
import re
from json import JSONDecodeError
from typing import Any


def _strip_markdown_fences(text: str) -> str:
    s = text.strip()
    if not s.startswith("```"):
        return s
    # Drop opening fence line (``` or ```json)
    lines = s.split("\n", 1)
    if len(lines) == 1:
        return s.strip("`")
    body = lines[1]
    # Remove closing ``` if present
    if "```" in body:
        body = body.rsplit("```", 1)[0]
    return body.strip()


def _decode_first_json_object(text: str) -> dict[str, Any] | None:
    decoder = json.JSONDecoder()
    for i, ch in enumerate(text):
        if ch != "{":
            continue
        try:
            obj, _ = decoder.raw_decode(text[i:])
            if isinstance(obj, dict):
                return obj
        except JSONDecodeError:
            continue
    return None


def parse_llm_json(raw: str, *, agent_name: str = "LLM") -> dict[str, Any]:
    """
    Parse a JSON object from model output. Raises ValueError with context on failure.
    """
    if not raw or not str(raw).strip():
        raise ValueError(f"{agent_name}: empty model response")

    cleaned = _strip_markdown_fences(str(raw).strip())
    # Drop a leading "json" label left on first line after fence strip
    if cleaned.lower().startswith("json"):
        nl = cleaned.find("\n")
        if nl != -1 and cleaned[:nl].strip().lower() == "json":
            cleaned = cleaned[nl + 1 :].strip()

    try:
        out = json.loads(cleaned)
        if not isinstance(out, dict):
            raise ValueError(f"{agent_name}: expected JSON object, got {type(out).__name__}")
        return out
    except JSONDecodeError as e:
        recovered = _decode_first_json_object(cleaned)
        if recovered is not None:
            return recovered
        snippet = cleaned[:500] + ("…" if len(cleaned) > 500 else "")
        raise ValueError(
            f"{agent_name}: invalid JSON ({e.msg} at line {e.lineno} col {e.colno}). "
            f"Snippet: {snippet!r}"
        ) from e
