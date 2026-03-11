from fastapi import APIRouter, HTTPException, Request

from app.models.schemas import ChatHistory, ChatRequest, ChatResponse
from app.services.chat_service import process_chat
from app.services.session_manager import session_manager

router = APIRouter(tags=["chat"])


@router.post("/sessions/{session_id}/chat", response_model=ChatResponse)
async def send_message(session_id: str, body: ChatRequest, request: Request):
    session = session_manager.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    base_url = str(request.base_url).rstrip("/")
    return await process_chat(session, body.message, base_url=base_url)


@router.get("/sessions/{session_id}/chat/history", response_model=ChatHistory)
async def get_chat_history(session_id: str):
    session = session_manager.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    return ChatHistory(session_id=session.id, messages=session.messages)
