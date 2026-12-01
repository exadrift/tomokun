"""
Tomokun Backend - Main Application Entry Point

This module initializes the FastAPI application and sets up the lifecycle
management for the audio conversation bot service.

The application provides REST API endpoints for:
- Scenario management (list and retrieve conversation scenarios)
- Session management (create, connect, and terminate audio sessions)

Key components:
- FastAPI: Web framework for API endpoints
- CORS middleware: Enables cross-origin requests from frontend
- SessionManager: Manages active conversation sessions
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.scenarios import router as scenarios_router
from app.api.sessions import router as sessions_router
from app.config import settings
from app.services.session_manager import session_manager


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifecycle manager.
    
    Handles startup and shutdown sequences for the application:
    - Startup: Logs initialization message
    - Shutdown: Gracefully closes all active sessions
    
    Args:
        app: The FastAPI application instance
        
    Yields:
        None
    """
    print("Audio Chat backend starting...")

    yield

    print("Shutting down active sessions...")

    # Collect all session IDs and close them gracefully
    async with session_manager._lock:
        session_ids = list(session_manager._sessions.keys())

    for session_id in session_ids:
        await session_manager.close(session_id)


# Initialize FastAPI application with metadata and lifespan handler
app = FastAPI(
    title="Audio Chat API",
    description="Realtime interactive audio chat using Pipecat",
    version="0.1.0",
    lifespan=lifespan,
)

# Configure CORS to allow frontend to communicate with backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers for different concerns
app.include_router(scenarios_router)
app.include_router(sessions_router)


@app.get("/api/health")
async def health():
    """
    Health check endpoint for load balancers and monitoring.
    
    Returns:
        dict: Status information indicating the service is operational
    """
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=True,
    )
