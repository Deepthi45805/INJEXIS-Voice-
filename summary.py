import re

def build_summary(text: str, limit: int = 650) -> str:
    """Deterministic offline summary used by the no-key demo mode."""
    cleaned = re.sub(r"\s+", " ", text).strip()
    if not cleaned:
        return "No readable invoice text was found."
    sentences = re.split(r"(?<=[.!?])\s+", cleaned)
    selected = " ".join(sentences[:4])
    if len(selected) > limit:
        selected = selected[:limit].rsplit(" ", 1)[0] + "…"
    return selected
