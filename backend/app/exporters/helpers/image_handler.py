"""Helpers for embedding images into DOCX and PDF reports."""
from __future__ import annotations

import base64
import os
from typing import Optional


def image_to_base64(image_path: str) -> Optional[str]:
    """
    Read an image file and return a base64-encoded data URI.
    Returns None if the file doesn't exist or can't be read.
    """
    if not image_path or not os.path.exists(image_path):
        return None
    try:
        with open(image_path, "rb") as f:
            data = f.read()
        ext = os.path.splitext(image_path)[1].lower().lstrip(".")
        mime_map = {
            "jpg": "image/jpeg",
            "jpeg": "image/jpeg",
            "png": "image/png",
            "gif": "image/gif",
            "webp": "image/webp",
            "svg": "image/svg+xml",
        }
        mime = mime_map.get(ext, "image/png")
        encoded = base64.b64encode(data).decode("utf-8")
        return f"data:{mime};base64,{encoded}"
    except OSError:
        return None


def get_image_dimensions(image_path: str) -> tuple[int, int]:
    """
    Return (width, height) in pixels for an image file.
    Returns (0, 0) on failure.
    """
    if not image_path or not os.path.exists(image_path):
        return (0, 0)
    try:
        from PIL import Image
        with Image.open(image_path) as img:
            return img.size
    except Exception:
        return (0, 0)


def embed_image_in_docx(doc, image_path: str, width_inches: float = 6.0):
    """
    Add an image to a python-docx Document object.
    Returns the added Picture object, or None on failure.
    """
    if not image_path or not os.path.exists(image_path):
        return None
    try:
        from docx.shared import Inches
        return doc.add_picture(image_path, width=Inches(width_inches))
    except Exception:
        return None
