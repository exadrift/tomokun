"""
Tomokun Backend - Sessions API

This module provides REST API endpoints for managing conversation sessions.
Sessions represent active WebRTC connections for real-time audio conversations.

Endpoints:
    POST /api/sessions - Create a new conversation session
    POST /api/sessions/{session_id}/offer - Handle WebRTC offer negotiation
    PATCH /api/sessions/{session_id}/offer - Handle WebRTC renegotiation
    GET /api/sessions/{session_id} - Get session status
    DELETE /api/sessions/{session_id} - Terminate a session
"""

import asyncio
import logging

from fastapi import APIRouter, HTTPException
from pipecat.transports.smallwebrtc.request_handler import (
    SmallWebRTCRequest,
    SmallWebRTCPatchRequest,
    SmallWebRTCRequestHandler,
)

from app.models.session import (
    CreateSessionRequest,
    CreateSessionResponse,
)
from app.scenarios.registry import get_scenario
from app.services.pipeline import build_pipeline
from app.services.session_manager import session_manager

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/sessions", tags=["sessions"])

webrtc_handler = SmallWebRTCRequestHandler()


@router.post("", response_model=CreateSessionResponse)
async def create_session(request: CreateSessionRequest):
    """
    Create a new conversation session.
    
    Args:
        request: Contains the scenario_id to configure the conversation
        
    Returns:
        CreateSessionResponse: Session ID and offer URL for WebRTC connection
        
    Raises:
        HTTPException: 404 if the scenario is not found
    """
    scenario = get_scenario(request.scenario_id)

    if scenario is None:
        raise HTTPException(
            status_code=404,
            detail="Scenario not found",
        )

    session = await session_manager.create(scenario)

    return CreateSessionResponse(
        session_id=session.id,
        offer_url=f"/api/sessions/{session.id}/offer",
    )


@router.post("/{session_id}/offer")
async def create_offer(
    session_id: str,
    request: SmallWebRTCRequest,
):
    """
    Handle WebRTC offer negotiation for a session.
    
    This endpoint:
    1. Creates the Pipecat pipeline (STT, LLM, TTS)
    2. Sets up the SmallWebRTC transport
    3. Configures the worker runner
    4. Handles client disconnect cleanup
    
    Args:
        session_id: The session identifier
        request: WebRTC offer request with SDP
        
    Returns:
        dict: WebRTC answer with SDP
        
    Raises:
        HTTPException: 404 if session is not found or not in created state
    """
    print("create offer ---------------------------------------------------------")
    session = await session_manager.get(session_id)

    if session is None or session.status != "created":
        raise HTTPException(
            status_code=404,
            detail="Session not found or already active",
        )

    async def on_connection(connection):
        """
        Callback executed when WebRTC connection is established.
        
        Args:
            connection: The SmallWebRTCConnection instance
        """
        session = await session_manager.get(session_id)

        if session is None:
            await connection.close()
            return

        try:
            print("building pipeline----------------------------------------", flush=True)
            transport, worker, runner = await build_pipeline(
                connection,
                session.scenario,
            )

            @transport.event_handler("on_client_disconnected")
            async def on_client_disconnected(transport, client):
                logger.info("Client disconnected: %s", session_id)

                # Do not await this here: cleanup waits for the runner,
                # which is currently executing this disconnect handler.
                asyncio.create_task(
                    session_manager.close(session_id)
                )

            runner_task = asyncio.create_task(runner.run())

            attached = await session_manager.attach_worker(
                session_id,
                worker,
                runner,
                runner_task,
            )

            if not attached:
                await runner.cancel()
                runner_task.cancel()

        except Exception:
            logger.exception(
                "Failed to start pipeline for session %s",
                session_id,
            )
            asyncio.create_task(
                session_manager.close(session_id)
            )
            raise

    try:
        return await webrtc_handler.handle_web_request(
            request,
            on_connection,
        )
    except Exception:
        logger.exception("WebRTC offer failed for %s", session_id)
        raise


@router.patch("/{session_id}/offer")
async def patch_offer(
    session_id: str,
    request: SmallWebRTCPatchRequest,
):
    """
    Handle WebRTC offer renegotiation (e.g., for ICE candidate updates).
    
    Args:
        session_id: The session identifier
        request: WebRTC patch request with updated SDP
        
    Returns:
        dict: Status confirmation
        
    Raises:
        HTTPException: 404 if session is not found or not active
    """
    session = await session_manager.get(session_id)

    if session is None or session.status != "active":
        raise HTTPException(
            status_code=404,
            detail="Active session not found",
        )

    await webrtc_handler.handle_patch_request(request)

    return {"status": "ok"}


@router.get("/{session_id}")
async def get_session(session_id: str):
    """
    Retrieve the status of a session.
    
    Args:
        session_id: The session identifier
        
    Returns:
        dict: Session details including scenario_id and current status
        
    Raises:
        HTTPException: 404 if the session is not found
    """
    session = await session_manager.get(session_id)

    if session is None:
        raise HTTPException(
            status_code=404,
            detail="Session not found",
        )

    return {
        "session_id": session.id,
        "scenario_id": session.scenario.id,
        "status": session.status,
    }


@router.delete("/{session_id}")
async def delete_session(session_id: str):
    """
    Terminate and clean up a session.
    
    Args:
        session_id: The session identifier
        
    Returns:
        dict: Status confirmation indicating session was closed
        
    Raises:
        HTTPException: 404 if the session is not found
    """
    session = await session_manager.get(session_id)

    if session is None:
        raise HTTPException(
            status_code=404,
            detail="Session not found",
        )

    await session_manager.close(session_id)

    return {"status": "closed"}
