import firebase_admin
from firebase_admin import credentials

from app.config import settings


def init_firebase() -> None:
    if settings.auth_disabled:
        return

    if firebase_admin._apps:
        return

    if settings.firebase_credentials_path:
        cred = credentials.Certificate(settings.firebase_credentials_path)
        firebase_admin.initialize_app(cred)
    else:
        # Uses GOOGLE_APPLICATION_CREDENTIALS env var or default credentials
        firebase_admin.initialize_app()
