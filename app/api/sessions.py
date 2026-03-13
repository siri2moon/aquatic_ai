from fastapi import APIRouter, Depends, HTTPException

from app.auth.dependencies import get_current_user
from app.auth.ownership import verify_owner
from app.models.schemas import SessionCreate, SessionInfo, SessionList
from app.models.user import FirebaseUser
from app.services.session_manager import session_manager

router = APIRouter(tags=["sessions"])


@router.post("/sessions", response_model=SessionInfo, status_code=201)
async def create_session(
    body: SessionCreate,
    user: FirebaseUser = Depends(get_current_user),
):
    session = session_manager.create(
        model=body.model, aspect_ratio=body.aspect_ratio, owner_uid=user.uid
    )
    return session.to_info()


@router.get("/sessions", response_model=SessionList)
async def list_sessions(user: FirebaseUser = Depends(get_current_user)):
    sessions = session_manager.list_by_user(user.uid)
    return SessionList(sessions=[s.to_info() for s in sessions])


@router.get("/sessions/{session_id}", response_model=SessionInfo)
async def get_session(
    session_id: str,
    user: FirebaseUser = Depends(get_current_user),
):
    session = session_manager.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    verify_owner(session, user)
    return session.to_info()


@router.delete("/sessions/{session_id}", status_code=204)
async def delete_session(
    session_id: str,
    user: FirebaseUser = Depends(get_current_user),
):
    session = session_manager.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    verify_owner(session, user)
    session_manager.delete(session_id)
