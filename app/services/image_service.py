from __future__ import annotations

import logging
from io import BytesIO

from google import genai
from google.genai import types
from PIL import Image

from app.config import settings
from app.models.schemas import AspectRatio, ImageModel
from app.storage.local_storage import save_image

logger = logging.getLogger(__name__)

_client: genai.Client | None = None


def get_client() -> genai.Client:
    global _client
    if _client is None:
        _client = genai.Client(api_key=settings.gemini_api_key)
    return _client


GEMINI_MODEL = "gemini-2.5-flash-image"
IMAGEN_MODEL = "imagen-3.0-generate-002"


async def generate_with_gemini(
    prompt: str,
    session_id: str,
    aspect_ratio: AspectRatio = AspectRatio.LANDSCAPE,
) -> list[dict]:
    """Generate image using Gemini Flash Image model."""
    client = get_client()

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_modalities=["IMAGE"],
            image_config=types.ImageConfig(aspect_ratio=aspect_ratio.value),
        ),
    )

    results = []
    if response.candidates:
        for part in response.candidates[0].content.parts:
            if part.inline_data is not None:
                image_data = part.inline_data.data
                image = Image.open(BytesIO(image_data))
                url = save_image(image, session_id)
                results.append({"url": url, "prompt_used": prompt})
                logger.info("Gemini image saved: %s", url)

    if not results:
        raise RuntimeError("Gemini did not return any images")

    return results


async def generate_with_imagen(
    prompt: str,
    session_id: str,
    aspect_ratio: AspectRatio = AspectRatio.LANDSCAPE,
) -> list[dict]:
    """Generate image using Imagen model."""
    client = get_client()

    response = client.models.generate_images(
        model=IMAGEN_MODEL,
        prompt=prompt,
        config=types.GenerateImagesConfig(
            number_of_images=1,
            aspect_ratio=aspect_ratio.value,
        ),
    )

    results = []
    for generated_image in response.generated_images:
        image = generated_image.image
        url = save_image(image, session_id)
        results.append({"url": url, "prompt_used": prompt})
        logger.info("Imagen image saved: %s", url)

    if not results:
        raise RuntimeError("Imagen did not return any images")

    return results


async def generate_image(
    prompt: str,
    session_id: str,
    model: ImageModel,
    aspect_ratio: AspectRatio = AspectRatio.LANDSCAPE,
) -> list[dict]:
    """Route to the appropriate image generation backend."""
    if model == ImageModel.GEMINI:
        return await generate_with_gemini(prompt, session_id, aspect_ratio)
    elif model == ImageModel.IMAGEN:
        return await generate_with_imagen(prompt, session_id, aspect_ratio)
    else:
        raise ValueError(f"Unknown model: {model}")
