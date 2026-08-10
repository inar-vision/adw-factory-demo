"""Turn a string into a URL-friendly slug."""


def slugify(text: str) -> str:
    return text.lower().replace(" ", "-")
