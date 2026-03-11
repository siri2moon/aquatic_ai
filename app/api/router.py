from fastapi import APIRouter

from app.api import chat, images, sessions

api_router = APIRouter(prefix="/api")
api_router.include_router(sessions.router)
api_router.include_router(chat.router)
api_router.include_router(images.router)
