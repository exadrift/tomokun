
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.scenarios import router as scenarios_router
from app.api.sessions import router as sessions_router
from app.config import settings
from app.services.session_manager import session_manager


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Audio Chat backend starting...")

    yield

    print("Shutting down active sessions...")

    async with session_manager._lock:
        session_ids = list(session_manager._sessions.keys())

    for session_id in session_ids:
        await session_manager.close(session_id)


app = FastAPI(
    title="Audio Chat API",
    description="Realtime interactive audio chat using Pipecat",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(scenarios_router)
app.include_router(sessions_router)


@app.get("/api/health")
async def health():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=True,
    )
