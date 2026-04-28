import os
import requests
from typing import Optional

from utils.parser import SYSTEM_PROMPT, extract_all_sections


ANTHROPIC_API_URL = "https://api.anthropic.com/v1/messages"
MODEL = "claude-sonnet-4-20250514"


def get_api_key() -> str:
    key = os.getenv("ANTHROPIC_API_KEY")
    if not key:
        raise ValueError("ANTHROPIC_API_KEY not set in .env")
    return key


def call_llm(
    code: str,
    error: str,
    language: str,
    previous_iterations: Optional[list] = None,
) -> dict:
    """
    Send code + error to Claude. Builds multi-turn conversation history
    from previous failed iterations so the LLM has full context.
    Returns parsed sections dict with keys:
        error_analysis, fixed_code, optimizations, execution_notes, edge_cases, raw_response
    """
    api_key = get_api_key()
    messages = []

    if previous_iterations:
        for prev in previous_iterations:
            messages.append({
                "role": "user",
                "content": (
                    f"Previous attempt failed.\n\n"
                    f"**Code tried:**\n```{language}\n{prev['fixed_code']}\n```\n\n"
                    f"**New error:**\n{prev['execution_error']}\n\n"
                    f"Please fix this again."
                ),
            })
            messages.append({"role": "assistant", "content": prev["llm_response"]})

    messages.append({
        "role": "user",
        "content": (
            f"**Language:** {language}\n\n"
            f"**Buggy Code:**\n```{language}\n{code}\n```\n\n"
            f"**Error:**\n```\n{error}\n```\n\n"
            f"Analyze the bug, fix the code, and provide optimizations."
        ),
    })

    payload = {
        "model": MODEL,
        "max_tokens": 4096,
        "system": SYSTEM_PROMPT.replace("{language}", language),
        "messages": messages,
    }

    headers = {
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }

    response = requests.post(ANTHROPIC_API_URL, json=payload, headers=headers, timeout=60)
    response.raise_for_status()

    raw = response.json()["content"][0]["text"]
    parsed = extract_all_sections(raw, language)
    parsed["raw_response"] = raw
    return parsed
