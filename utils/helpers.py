"""Utility helpers: logging, token counting, text cleaning."""

import logging
import re
import tiktoken
from typing import Optional


def setup_logger(name: str, level: int = logging.INFO) -> logging.Logger:
    """Create a named logger with a consistent format."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            "[%(asctime)s] %(levelname)s %(name)s — %(message)s",
            datefmt="%H:%M:%S",
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    logger.setLevel(level)
    return logger


def count_tokens(text: str, model: str = "gpt-4o") -> int:
    """Return approximate token count for a string."""
    try:
        enc = tiktoken.encoding_for_model(model)
    except KeyError:
        enc = tiktoken.get_encoding("cl100k_base")
    return len(enc.encode(text))


def truncate_to_token_limit(text: str, max_tokens: int = 1500, model: str = "gpt-4o") -> str:
    """Truncate text so it fits within max_tokens."""
    try:
        enc = tiktoken.encoding_for_model(model)
    except KeyError:
        enc = tiktoken.get_encoding("cl100k_base")
    tokens = enc.encode(text)
    if len(tokens) <= max_tokens:
        return text
    return enc.decode(tokens[:max_tokens])


def clean_text(text: str) -> str:
    """Remove excessive whitespace and non-printable characters."""
    text = re.sub(r"[\r\n\t]+", " ", text)
    text = re.sub(r" {2,}", " ", text)
    text = re.sub(r"[^\x20-\x7E\n]", "", text)
    return text.strip()


def deduplicate_urls(urls: list[str]) -> list[str]:
    """Return unique URLs preserving order."""
    seen: set[str] = set()
    result: list[str] = []
    for url in urls:
        normalized = url.rstrip("/").lower()
        if normalized not in seen:
            seen.add(normalized)
            result.append(url)
    return result


def slugify(text: str) -> str:
    """Convert a title to a markdown anchor slug."""
    return re.sub(r"[^a-z0-9-]", "", re.sub(r"\s+", "-", text.lower()))


def safe_get(d: dict, *keys, default=None):
    """Safely traverse nested dicts."""
    for key in keys:
        if not isinstance(d, dict):
            return default
        d = d.get(key, default)
    return d
