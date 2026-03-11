from fastapi import APIRouter, HTTPException

from app.models.schemas import SessionCreate, SessionInfo, SessionList
from app.services.session_manager import session_manager

router = APIRouter(tags=["sessions"])


@router.post("/sessions", response_model=SessionInfo, status_code=201)
async def create_session(body: SessionCreate):
    session = session_manager.create(model=body.model, aspect_ratio=body.aspect_ratio)
    return session.to_info()


@router.get("/sessions", response_model=SessionList)
async def list_sessions():
    sessions = session_manager.list_all()
    return SessionList(sessions=[s.to_info() for s in sessions])


@router.get("/sessions/{session_id}", response_model=SessionInfo)
async def get_session(session_id: str):
    session = session_manager.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session.to_info()


@router.delete("/sessions/{session_id}", status_code=204)
async def delete_session(session_id: str):
    if not session_manager.delete(session_id):
        raise HTTPException(status_code=404, detail="Session not found")
