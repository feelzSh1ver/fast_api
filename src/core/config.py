from pydantic import SecretStr
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    ORIGINS: str = ""
    PORT: int = 8000
    ROOT_PATH: str = "/api/v1"
    BASE_URL: str = "http://127.0.0.1:8000"

    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    SECRET_AUTH_KEY: SecretStr = SecretStr("change-me-in-production")
    AUTH_ALGORITHM: str = "HS256"

    POSTGRES_URL: str = "postgresql://postgres:postgres@localhost:5432/fastapi_db"
    MEDIA_DIR: str = "media"


settings = Settings()
