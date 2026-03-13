from __future__ import annotations

import uuid
from datetime import datetime, timedelta

from app.config import settings
from app.models.schemas import (
    AspectRatio,
    ChatImage,
    ChatMessage,
    ImageModel,
    MessageRole,
    SessionInfo,
)


class Session:
    def __init__(self, model: ImageModel, aspect_ratio: AspectRatio, owner_uid: str = "") -> None:
        self.id = uuid.uuid4().hex[:12]
        self.model = model
        self.aspect_ratio = aspect_ratio
        self.owner_uid = owner_uid
        self.created_at = datetime.utcnow()
        self.messages: list[ChatMessage] = []
        self.images: list[dict] = []
        self.last_specs: dict | None = None
        self.last_prompt: str | None = None
        self._touch()

    def _touch(self) -> None:
        self.last_active = datetime.utcnow()

    @property
    def is_expired(self) -> bool:
        ttl = timedelta(minutes=settings.session_ttl_minutes)
        return datetime.utcnow() - self.last_active > ttl

    def add_message(
        self,
        role: MessageRole,
        content: str,
        images: list[ChatImage] | None = None,
    ) -> ChatMessage:
        self._touch()
        msg = ChatMessage(
            role=role,
            content=content,
            images=images or [],
            timestamp=datetime.utcnow(),
        )
        self.messages.append(msg)
        return msg

    def add_image(self, url: str, prompt_used: str) -> None:
        self._touch()
        self.images.append(
            {
                "url": url,
                "prompt_used": prompt_used,
                "model": self.model,
                "created_at": datetime.utcnow(),
            }
        )

    def to_info(self) -> SessionInfo:
        return SessionInfo(
            id=self.id,
            model=self.model,
            aspect_ratio=self.aspect_ratio,
            created_at=self.created_at,
            message_count=len(self.messages),
            images_generated=len(self.images),
            owner_uid=self.owner_uid,
        )

    def get_conversation_history(self) -> list[dict]:
        """Return conversation as list of dicts for Gemini API."""
        history = []
        for msg in self.messages:
            history.append({"role": msg.role.value, "parts": [{"text": msg.content}]})
        return history


class SessionManager:
    def __init__(self) -> None:
        self._sessions: dict[str, Session] = {}

    def create(self, model: ImageModel, aspect_ratio: AspectRatio, owner_uid: str = "") -> Session:
        session = Session(model=model, aspect_ratio=aspect_ratio, owner_uid=owner_uid)
        self._sessions[session.id] = session
        self._cleanup_expired()
        return session

    def list_by_user(self, uid: str) -> list[Session]:
        self._cleanup_expired()
        return [s for s in self._sessions.values() if s.owner_uid == uid]

    def get(self, session_id: str) -> Session | None:
        session = self._sessions.get(session_id)
        if session and session.is_expired:
            del self._sessions[session_id]
            return None
        return session

    def list_all(self) -> list[Session]:
        self._cleanup_expired()
        return list(self._sessions.values())

    def delete(self, session_id: str) -> bool:
        if session_id in self._sessions:
            del self._sessions[session_id]
            return True
        return False

    def _cleanup_expired(self) -> None:
        expired = [
            sid for sid, s in self._sessions.items() if s.is_expired
        ]
        for sid in expired:
            del self._sessions[sid]


session_manager = SessionManager()
