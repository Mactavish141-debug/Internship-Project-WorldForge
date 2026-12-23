from fastapi import APIRouter

from backend.config.settings import settings

router = APIRouter(tags=["health"])


@router.get("/health")
def read_health() -> dict[str, str]:
    return {
        "status": "healthy",
        "application": settings.application_title,
        "version": settings.application_version,
    }
