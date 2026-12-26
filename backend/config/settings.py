
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    application_title: str = "WorldForge Backend"
    application_version: str = "0.1.0"
    api_v1_prefix: str = "/api/v1"
    frontend_origin: str = "http://localhost:5173"

    # WebRTC ICE server configuration
    stun_server_url: str = "stun:stun.l.google.com:19302"

    # Optional TURN server configuration
    turn_server_url: str | None = None
    turn_username: str | None = None
    turn_password: str | None = None


settings = Settings()
