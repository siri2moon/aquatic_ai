from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    gemini_api_key: str = ""
    image_dir: str = "generated_images"
    session_ttl_minutes: int = 60
    host: str = "0.0.0.0"
    port: int = 8000

    model_config = {"env_prefix": "AQUATIC_"}


settings = Settings()
