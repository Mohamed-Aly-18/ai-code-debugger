import re
from typing import Optional


SYSTEM_PROMPT = """You are an expert AI Debugging Assistant.
Respond in exactly this structured format:

## 1. Error Analysis
[Root cause of the error]

## 2. Bug Fix
```{language}
[Complete fixed code]
```

## 3. Optimization Suggestions
[Performance, readability, or best practice improvements]

## 4. Execution Notes
[Runtime behavior, dependencies, or environment notes]

## 5. Edge Cases
[Edge cases the fix handles or should consider]

Be precise and minimal. Only fix what is broken."""


def extract_section(response: str, section_number: int, section_name: str) -> str:
    pattern = rf"##\s*{section_number}\.\s*{section_name}\s*\n(.*?)(?=##\s*\d+\.|$)"
    match = re.search(pattern, response, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()
    return ""


def extract_code_block(response: str, language: str = "python") -> Optional[str]:
    patterns = [
        rf"```{re.escape(language)}\s*\n([\s\S]*?)```",
        rf"```{re.escape(language.upper())}\s*\n([\s\S]*?)```",
        r"```(?:python|javascript|js|py)?\s*\n([\s\S]*?)```",
    ]
    for pattern in patterns:
        match = re.search(pattern, response, re.IGNORECASE)
        if match:
            code = match.group(1).strip()
            if len(code) > 5:
                return code
    return None


def extract_all_sections(response: str, language: str = "python") -> dict:
    bug_fix_section = extract_section(response, 2, "Bug Fix")
    fixed_code = extract_code_block(bug_fix_section or response, language)

    error_analysis = extract_section(response, 1, "Error Analysis")
    if not error_analysis:
        stripped = re.sub(r"```[\s\S]*?```", "", response)
        stripped = re.sub(r"^[#*\s].*$", "", stripped, flags=re.MULTILINE)
        paras = [p.strip() for p in stripped.split("\n\n") if len(p.strip()) > 30]
        error_analysis = paras[0] if paras else ""

    return {
        "error_analysis": error_analysis or "Could not parse analysis.",
        "fixed_code": fixed_code or "",
        "optimizations": extract_section(response, 3, "Optimization Suggestions") or "No optimizations suggested.",
        "execution_notes": extract_section(response, 4, "Execution Notes") or "No special execution notes.",
        "edge_cases": extract_section(response, 5, "Edge Cases") or "No edge cases identified.",
    }


def validate_code(code: str) -> tuple[bool, str]:
    if not code or not code.strip():
        return False, "Code cannot be empty"
    if len(code) > 50000:
        return False, "Code exceeds maximum length of 50,000 characters"
    return True, ""


def validate_language(language: str) -> tuple[bool, str]:
    supported = {"python", "javascript", "js"}
    if language.lower() not in supported:
        return False, f"Unsupported language. Supported: {', '.join(supported)}"
    return True, ""


def normalize_language(language: str) -> str:
    mapping = {"js": "javascript", "javascript": "javascript", "python": "python"}
    return mapping.get(language.lower(), language.lower())
