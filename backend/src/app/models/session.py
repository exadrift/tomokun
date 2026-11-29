
# app/models/session.py

from typing import Literal
from pydantic import BaseModel, Field


class AudioConfig(BaseModel):
    sample_rate: int = Field(default=16000, ge=8000, le=48000)


class CreateSessionRequest(BaseModel):
    scenario_id: str
    audio: AudioConfig = Field(default_factory=AudioConfig)


class CreateSessionResponse(BaseModel):
    session_id: str
    status: Literal["created"] = "created"
    offer_url: str


class SessionStatus(BaseModel):
    session_id: str
    scenario_id: str
    status: str
