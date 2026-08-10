"""Shorten a string to a maximum length, marking the cut with a suffix."""


def truncate(text: str, max_length: int, suffix: str = "...") -> str:
    """Shorten ``text`` to at most ``max_length`` characters.

    ``text`` is returned unchanged when it already fits. Otherwise it is cut
    short and ``suffix`` is appended, so the result is exactly ``max_length``
    characters. When ``max_length`` cannot fit ``suffix`` itself, the suffix
    truncated to ``max_length`` is returned.
    """
    if len(text) <= max_length:
        return text
    if max_length <= len(suffix):
        return suffix[:max_length]
    return text[: max_length - len(suffix)] + suffix
