from datetime import datetime
from typing import Any
from pydantic import BaseModel, Field

class EventIn(BaseModel):
    source_system: str = Field(examples=["fake_web", "cowrie"])
    event_type: str
    attacker_ip: str
    session_id: str | None = None
    raw: dict[str, Any] = {}
    normalized: dict[str, Any] = {}

class EventOut(EventIn):
    id: int
    session_id: str
    severity: str
    created_at: datetime
    class Config: from_attributes = True

class ScoreResult(BaseModel):
    score: float
    severity: str
    reasons: list[str]
    recommended_response: str
    ml_label: str = "unknown"
    ml_confidence: float = 0.0

class SessionOut(BaseModel):
    id: str; attacker_ip: str; source_system: str; status: str; risk_score: float; severity: str; started_at: datetime; last_seen: datetime
    class Config: from_attributes = True

class IncidentOut(BaseModel):
    id: int; session_id: str; attacker_ip: str; source_system: str; severity: str; score: float; status: str; title: str; summary: str; reasons: list[str]; recommended_response: str; created_at: datetime
    class Config: from_attributes = True

class ResponseIn(BaseModel):
    action_type: str
    incident_id: int | None = None
    session_id: str | None = None
    target: str

class ResponseOut(BaseModel):
    id: int; action_type: str; target: str; status: str; details: dict[str, Any]; created_at: datetime
    class Config: from_attributes = True

class ReportOut(BaseModel):
    id: int; incident_id: int; format: str; path: str; created_at: datetime
    class Config: from_attributes = True
