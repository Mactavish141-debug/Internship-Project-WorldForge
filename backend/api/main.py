
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.api.routes.actions import router as actions_router
from backend.api.routes.health import router as health_router
from backend.api.routes.sessions import router as sessions_router
from backend.api.routes.webrtc import router as webrtc_router
from backend.config.settings import settings
from backend.services.session_manager import (
    InvalidSessionStateError,
    SessionNotFoundError,
)

app = FastAPI(
    title=settings.application_title,
    version=settings.application_version,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router, prefix=settings.api_v1_prefix)
app.include_router(sessions_router, prefix=settings.api_v1_prefix)
app.include_router(actions_router, prefix=settings.api_v1_prefix)
app.include_router(webrtc_router, prefix=settings.api_v1_prefix)


@app.exception_handler(SessionNotFoundError)
async def session_not_found_handler(
    _: Request, exc: SessionNotFoundError
) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(InvalidSessionStateError)
async def invalid_session_state_handler(
    _: Request, exc: InvalidSessionStateError
) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": str(exc)})


@app.get("/")
def read_root() -> dict[str, str]:
    return {"message": "Welcome to WorldForge Backend"}
