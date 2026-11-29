import re

def redact_sensitive(text: str) -> str:
    """Mask common identifiers before text is used by an optional AI provider."""
    patterns = [
        (r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b", "[REDACTED_EMAIL]"),
        (r"\b\d{10}\b", "[REDACTED_PHONE]"),
        (r"\b\d{12}\b", "[REDACTED_ID]"),
        (r"\b(?:\d[ -]*?){13,16}\b", "[REDACTED_CARD]"),
        (r"(?i)(account\s*(?:no|number)?\s*[:#]?\s*)[0-9]{8,18}", r"\1[REDACTED_ACCOUNT]"),
    ]
    result = text
    for pattern, replacement in patterns:
        result = re.sub(pattern, replacement, result)
    return result
