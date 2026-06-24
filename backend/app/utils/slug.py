from slugify import slugify as _slugify


def make_slug(text: str) -> str:
    """Convert text to a URL-safe slug."""
    return _slugify(text, max_length=128, word_boundary=True)
