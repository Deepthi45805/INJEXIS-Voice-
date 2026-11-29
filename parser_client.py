import os
import requests

PARSER_URL = os.getenv("PARSER_URL", "http://parser:8001/parse")

def extract_text(filename: str, content: bytes) -> str:
    """Send bytes to the isolated parser service; never execute uploaded content."""
    response = requests.post(
        PARSER_URL,
        files={"file": (filename, content)},
        timeout=45,
    )
    response.raise_for_status()
    return response.json().get("text", "")
