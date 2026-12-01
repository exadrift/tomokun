
"""
Tomokun Backend - Session Models

This module defines Pydantic models for session-related API requests and responses.
These models enforce data validation and type safety for session management endpoints.
"""

from typing import Literal
from pydantic import BaseModel, Field


class AudioConfig(BaseModel):
    """
    Configuration for audio session parameters.
    
    Attributes:
        sample_rate: Audio sample rate in Hz (must be between 8000 and 48000)
    """
    sample_rate: int = Field(default=16000, ge=8000, le=48000)


class CreateSessionRequest(BaseModel):
    """
    Request model for creating a new session.
    
    Attributes:
        scenario_id: The ID of the scenario to use for this session
        audio: Audio configuration parameters
    """
    scenario_id: str
    audio: AudioConfig = Field(default_factory=AudioConfig)


class CreateSessionResponse(BaseModel):
    """
    Response model for session creation.
    
    Attributes:
        session_id: The unique identifier for the created session
        status: The initial status of the session (always "created")
        offer_url: The URL to POST WebRTC offer data
    """
    session_id: str
    status: Literal["created"] = "created"
    offer_url: str


class SessionStatus(BaseModel):
    """
    Model representing the status of a session.
    
    Attributes:
        session_id: The unique session identifier
        scenario_id: The scenario being used
        status: Current session state
    """
    session_id: str
    scenario_id: str
    status: str
