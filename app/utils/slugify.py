"""Slug generation utility."""

import re
import unicodedata
from typing import Optional


def slugify(text: str, max_length: int = 200) -> str:
    """Convert text to URL-friendly slug.

    Examples:
        >>> slugify("Hello World!")
        'hello-world'
        >>> slugify("Python & FastAPI Blog")
        'python-fastapi-blog'
    """
    # Normalize unicode characters
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    # Convert to lowercase
    text = text.lower()
    # Remove non-alphanumeric characters (except spaces and hyphens)
    text = re.sub(r"[^a-z0-9\s-]", "", text)
    # Replace spaces with hyphens
    text = re.sub(r"\s+", "-", text)
    # Remove consecutive hyphens
    text = re.sub(r"-+", "-", text)
    # Strip leading/trailing hyphens
    text = text.strip("-")
    # Truncate
    if max_length and len(text) > max_length:
        text = text[:max_length].rstrip("-")
    return text