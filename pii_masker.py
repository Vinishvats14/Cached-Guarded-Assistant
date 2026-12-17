import re
from typing import Dict, Tuple

PII_PATTERNS: Dict[str, str] = {
    "EMAIL": r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+",
    "PHONE": r"\b(?:\+91[-\s]?)?[6-9]\d{9}\b",
    "API_KEY": r"\b(?:sk-|ghp_|AIza)[a-zA-Z0-9_-]{12,}\b",
    "CARD_OR_ID": r"\b\d{4}[-\s]?\d{4}[-\s]?\d{4}\b",
}


def mask_pii(text: str) -> Tuple[str, Dict[str, str]]:
    """Sensitive tokens ko placeholders se replace karta hai aur restore map return karta hai."""
    token_map: Dict[str, str] = {}
    masked_text = text

    for label, pattern in PII_PATTERNS.items():
        matches = list(dict.fromkeys(re.findall(pattern, masked_text)))
        for idx, match in enumerate(matches, start=1):
            placeholder = f"<<{label}_{idx}>>"
            token_map[placeholder] = match
            masked_text = masked_text.replace(match, placeholder)

    return masked_text, token_map


def unmask_pii(text: str, token_map: Dict[str, str]) -> str:
    """Response mein placeholders ko original values se restore karta hai."""
    restored = text
    for placeholder, original in token_map.items():
        restored = restored.replace(placeholder, original)
    return restored