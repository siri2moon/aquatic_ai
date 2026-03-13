from fastapi import HTTPException, status

from app.models.user import FirebaseUser
from app.services.session_manager import Session


def verify_owner(session: Session, user: FirebaseUser) -> None:
    if session.owner_uid and session.owner_uid != user.uid:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have access to this session",
        )
