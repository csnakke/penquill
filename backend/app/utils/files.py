import os
import re
import unicodedata


def safe_filename(filename: str) -> str:
    """
    Sanitize a filename by:
    - Normalizing unicode
    - Removing path separators and null bytes
    - Replacing whitespace and special chars with underscores
    - Stripping leading dots (hidden files) and excessive dots
    """
    # Normalize unicode
    filename = unicodedata.normalize("NFKD", filename)
    # Encode to ASCII, ignoring non-ASCII characters
    filename = filename.encode("ascii", "ignore").decode("ascii")
    # Remove path separators and null bytes
    filename = filename.replace("/", "").replace("\\", "").replace("\x00", "")
    # Replace whitespace with underscores
    filename = re.sub(r"\s+", "_", filename)
    # Remove characters that are not alphanumeric, dot, dash, or underscore
    filename = re.sub(r"[^\w.\-]", "_", filename)
    # Collapse multiple dots
    filename = re.sub(r"\.{2,}", ".", filename)
    # Strip leading dots
    filename = filename.lstrip(".")
    # Fallback if empty
    if not filename:
        filename = "upload"
    return filename


def ensure_dir(path: str) -> None:
    """Create a directory and all parents if they don't exist."""
    os.makedirs(path, exist_ok=True)
