from __future__ import annotations

import enum
from datetime import datetime

from pydantic import BaseModel, Field


# --- Enums ---

class ImageModel(str, enum.Enum):
    GEMINI = "gemini"
    IMAGEN = "imagen"


class AspectRatio(str, enum.Enum):
    SQUARE = "1:1"
    LANDSCAPE = "16:9"
    PORTRAIT = "9:16"
    WIDE = "3:2"
    TALL = "2:3"


class MessageRole(str, enum.Enum):
    USER = "user"
    ASSISTANT = "assistant"


# --- Session ---

class SessionCreate(BaseModel):
    model: ImageModel = ImageModel.GEMINI
    aspect_ratio: AspectRatio = AspectRatio.LANDSCAPE


class SessionInfo(BaseModel):
    id: str
    model: ImageModel
    aspect_ratio: AspectRatio
    created_at: datetime
    message_count: int = 0
    images_generated: int = 0
    owner_uid: str = ""


class SessionList(BaseModel):
    sessions: list[SessionInfo]


# --- Products ---

class ProductRecommendation(BaseModel):
    id: str
    name: str
    link: str
    category: str
    description: str
    price_range: str
    image_url: str = ""
    match_score: int = 0


# --- Chat ---

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)


class ChatImage(BaseModel):
    url: str
    prompt_used: str


class ChatMessage(BaseModel):
    role: MessageRole
    content: str
    images: list[ChatImage] = []
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ChatResponse(BaseModel):
    message: str
    images: list[ChatImage] = []
    ready_to_generate: bool = False
    recommended_products: list[ProductRecommendation] = []


class ChatHistory(BaseModel):
    session_id: str
    messages: list[ChatMessage]


# --- Images ---

class ImageInfo(BaseModel):
    url: str
    prompt_used: str
    model: ImageModel
    created_at: datetime


class ImageList(BaseModel):
    session_id: str
    images: list[ImageInfo]


class RegenerateRequest(BaseModel):
    prompt_override: str | None = None


class RegenerateResponse(BaseModel):
    images: list[ChatImage]
