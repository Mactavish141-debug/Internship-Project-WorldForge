from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    application_title: str = "WorldForge Backend"
    application_version: str = "0.1.0"
    api_v1_prefix: str = "/api/v1"
    frontend_origin: str = "http://localhost:5173"


settings = Settings()
