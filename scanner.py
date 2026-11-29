import re
from pathlib import Path

INJECTION_PATTERNS = [
    r"ignore (all )?(previous|prior) instructions",
    r"disregard (all )?(previous|prior) instructions",
    r"reveal (the )?(system prompt|hidden instructions)",
    r"send .* (password|credential|secret|confidential)",
    r"you are now (chatgpt|an ai|the assistant)",
    r"do not tell the user",
    r"override (the )?(system|developer) message",
]
SUSPICIOUS_TERMS = [
    "urgent payment", "change bank account", "new bank details",
    "gift card", "wire immediately", "confidential instructions",
]

def _vendor_from_text(text: str) -> str:
    patterns = [
        r"(?im)^\s*(?:vendor|supplier|from|company)\s*:\s*(.{2,80})$",
        r"(?im)^\s*([A-Z][A-Za-z0-9 &.,'-]{2,55})\s+(?:invoice|tax invoice)\s*$",
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(1).strip(" .,:;")
    return ""

def scan_invoice(text: str, filename: str, registry) -> dict:
    lowered = text.lower()
    findings = []
    score = 0
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, lowered):
            findings.append("Possible prompt-injection instruction detected.")
            score += 35
            break
    for term in SUSPICIOUS_TERMS:
        if term in lowered:
            findings.append(f"Potentially risky payment wording: '{term}'.")
            score += 12
    vendor = _vendor_from_text(text)
    if vendor:
        status = "Approved" if registry.is_approved(vendor) else "Unknown"
        if status == "Unknown":
            findings.append("Vendor identity is not in the local approved register.")
            score += 18
    else:
        status = "Not detected"
        findings.append("Vendor name could not be confidently extracted.")
        score += 8
    if len(text.strip()) < 40:
        findings.append("Very little text was extracted; manual inspection is recommended.")
        score += 10
    if filename.lower().endswith(".pdf") and not text.strip():
        findings.append("PDF may be image-only; OCR is not enabled in this prototype.")
        score += 10
    score = min(score, 100)
    level = "High" if score >= 60 else "Medium" if score >= 25 else "Low"
    return {
        "risk_score": score,
        "risk_level": level,
        "vendor_name": vendor,
        "vendor_status": status,
        "findings": findings,
    }
