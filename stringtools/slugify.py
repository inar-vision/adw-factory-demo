"""Turn a string into a URL-friendly slug."""

import re


def slugify(text: str) -> str:
    """Lowercase ``text`` and reduce it to a URL-friendly slug.

    Punctuation is dropped, runs of whitespace and hyphens collapse to a
    single hyphen, and leading/trailing hyphens are trimmed.
    """
    text = text.lower()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[-\s]+", "-", text)
    return text.strip("-")
