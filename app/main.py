import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.router import api_router
from app.auth.firebase import init_firebase
from app.config import settings

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    init_firebase()
    logger.info("Firebase Auth initialized (disabled=%s)", settings.auth_disabled)

    image_dir = Path(settings.image_dir)
    image_dir.mkdir(parents=True, exist_ok=True)
    logger.info("Image directory ready: %s", image_dir.resolve())
    if not settings.gemini_api_key:
        logger.warning("AQUATIC_GEMINI_API_KEY is not set — image generation will fail")
    yield
    # Shutdown
    logger.info("Shutting down Aquatic AI")


app = FastAPI(
    title="Aquatic AI",
    description="AI-powered aquarium design assistant with image generation",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for generated images
image_dir = Path(settings.image_dir)
image_dir.mkdir(parents=True, exist_ok=True)
app.mount("/static/images", StaticFiles(directory=str(image_dir)), name="images")

# Include API routes
app.include_router(api_router)


@app.get("/health")
async def health():
    return {"status": "ok"}
