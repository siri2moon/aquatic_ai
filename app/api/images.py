from fastapi import APIRouter, Depends, HTTPException, Request

from app.auth.dependencies import get_current_user
from app.auth.ownership import verify_owner
from app.models.schemas import (
    ChatImage,
    ImageInfo,
    ImageList,
    RegenerateRequest,
    RegenerateResponse,
)
from app.models.user import FirebaseUser
from app.services.image_service import generate_image
from app.services.session_manager import session_manager

router = APIRouter(tags=["images"])


@router.get("/sessions/{session_id}/images", response_model=ImageList)
async def list_images(
    session_id: str,
    request: Request,
    user: FirebaseUser = Depends(get_current_user),
):
    session = session_manager.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    verify_owner(session, user)

    base_url = str(request.base_url).rstrip("/")
    images = [
        ImageInfo(
            url=f"{base_url}{img['url']}",
            prompt_used=img["prompt_used"],
            model=img["model"],
            created_at=img["created_at"],
        )
        for img in session.images
    ]
    return ImageList(session_id=session.id, images=images)


@router.post("/sessions/{session_id}/regenerate", response_model=RegenerateResponse)
async def regenerate_image(
    session_id: str,
    request: Request,
    user: FirebaseUser = Depends(get_current_user),
    body: RegenerateRequest | None = None,
):
    session = session_manager.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    verify_owner(session, user)

    prompt = (body.prompt_override if body and body.prompt_override else None) or session.last_prompt
    if not prompt:
        raise HTTPException(
            status_code=400,
            detail="No previous prompt to regenerate from. Send a chat message first.",
        )

    try:
        results = await generate_image(
            prompt=prompt,
            session_id=session.id,
            model=session.model,
            aspect_ratio=session.aspect_ratio,
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Image generation failed: {e}")

    base_url = str(request.base_url).rstrip("/")
    chat_images = []
    for img in results:
        session.add_image(img["url"], img["prompt_used"])
        chat_images.append(ChatImage(url=f"{base_url}{img['url']}", prompt_used=img["prompt_used"]))

    return RegenerateResponse(images=chat_images)
