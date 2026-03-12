from __future__ import annotations

import logging

from google import genai
from google.genai import types

from app.models.schemas import ChatImage, ChatResponse, MessageRole, ProductRecommendation
from app.prompts.system_prompt import SYSTEM_PROMPT
from app.services.image_service import generate_image, get_client
from app.services.product_service import match_products
from app.services.prompt_builder import build_image_prompt, extract_specs_json
from app.services.session_manager import Session

logger = logging.getLogger(__name__)

READY_MARKER = "[READY_TO_GENERATE]"


async def process_chat(session: Session, user_message: str, base_url: str = "") -> ChatResponse:
    """Process a user message: run multi-turn chat, detect readiness, generate images."""
    # Record user message
    session.add_message(MessageRole.USER, user_message)

    # Build conversation for Gemini
    contents = _build_contents(session)

    # Call Gemini for chat response
    client = get_client()
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
        ),
    )

    assistant_text = response.text or ""

    # Check if assistant indicates readiness to generate
    if READY_MARKER in assistant_text:
        return await _handle_generation(session, assistant_text, base_url=base_url)

    # Normal follow-up response
    session.add_message(MessageRole.ASSISTANT, assistant_text)
    return ChatResponse(
        message=assistant_text,
        images=[],
        ready_to_generate=False,
    )


async def _handle_generation(session: Session, assistant_text: str, base_url: str = "") -> ChatResponse:
    """Extract specs, build prompt, generate image, return response."""
    # Split text at marker
    marker_idx = assistant_text.index(READY_MARKER)
    user_facing_text = assistant_text[:marker_idx].strip()
    specs_text = assistant_text[marker_idx:]

    # Extract specs JSON
    specs = extract_specs_json(specs_text)
    recommended_products: list[ProductRecommendation] = []
    if specs is None:
        # Fallback: use the raw text after marker as prompt
        logger.warning("Could not parse specs JSON, using fallback prompt")
        prompt = specs_text.replace(READY_MARKER, "").strip()
        if not prompt:
            prompt = user_facing_text
    else:
        session.last_specs = specs
        prompt = build_image_prompt(specs)
        # Match affiliate products based on specs
        recommended_products = [
            ProductRecommendation(**p) for p in match_products(specs)
        ]

    session.last_prompt = prompt

    # Generate image
    try:
        image_results = await generate_image(
            prompt=prompt,
            session_id=session.id,
            model=session.model,
            aspect_ratio=session.aspect_ratio,
        )
    except Exception as e:
        logger.error("Image generation failed: %s", e)
        error_msg = f"{user_facing_text}\n\nI had the design ready, but image generation encountered an error: {e}. Please try again or adjust your preferences."
        session.add_message(MessageRole.ASSISTANT, error_msg)
        return ChatResponse(
            message=error_msg,
            images=[],
            ready_to_generate=True,
            recommended_products=recommended_products,
        )

    # Record images
    chat_images = []
    for img in image_results:
        session.add_image(img["url"], img["prompt_used"])
        full_url = f"{base_url}{img['url']}" if base_url else img["url"]
        chat_images.append(ChatImage(url=full_url, prompt_used=img["prompt_used"]))

    # Build response message
    response_msg = user_facing_text if user_facing_text else "Here's your aquarium design!"
    session.add_message(MessageRole.ASSISTANT, response_msg, images=chat_images)

    return ChatResponse(
        message=response_msg,
        images=chat_images,
        ready_to_generate=True,
        recommended_products=recommended_products,
    )


def _build_contents(session: Session) -> list[types.Content]:
    """Build Gemini API contents from session history."""
    contents = []
    for msg in session.messages:
        role = "user" if msg.role == MessageRole.USER else "model"
        contents.append(types.Content(role=role, parts=[types.Part(text=msg.content)]))
    return contents
