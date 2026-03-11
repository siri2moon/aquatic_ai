from __future__ import annotations

import uuid
from io import BytesIO
from pathlib import Path

from PIL import Image

from app.config import settings


def get_image_dir() -> Path:
    path = Path(settings.image_dir)
    path.mkdir(parents=True, exist_ok=True)
    return path


def save_image(image: Image.Image, session_id: str) -> str:
    """Save a PIL Image to local storage. Returns the relative URL path."""
    image_dir = get_image_dir()
    filename = f"{session_id}_{uuid.uuid4().hex[:8]}.png"
    filepath = image_dir / filename
    image.save(filepath, format="PNG")
    return f"/static/images/{filename}"


def save_image_bytes(data: bytes, session_id: str) -> str:
    """Save raw image bytes to local storage. Returns the relative URL path."""
    image = Image.open(BytesIO(data))
    return save_image(image, session_id)
