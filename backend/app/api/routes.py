from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session as DBSession
from app.config import settings
from app.db import get_db
from app.models import Event, Incident, Report, ResponseAction, Session
from app.reporting.generator import generate_report
from app.response.actions import execute_response
from app.schemas import EventIn, EventOut, IncidentOut, ReportOut, ResponseIn, ResponseOut, SessionOut
from app.services.event_service import ingest_event

router = APIRouter()

def auth(x_acis_key: str | None = Header(default=None)):
    if settings.acis_api_key and x_acis_key != settings.acis_api_key:
        raise HTTPException(401, "invalid API key")

@router.get("/health")
def health(): return {"status":"ok", "service":"acis-backend"}

@router.post("/events", response_model=EventOut, dependencies=[Depends(auth)])
def events(payload: EventIn, db: DBSession = Depends(get_db)):
    event, _, _ = ingest_event(db, payload); return event

@router.get("/events", response_model=list[EventOut])
def list_events(limit: int = 100, db: DBSession = Depends(get_db)):
    return db.query(Event).order_by(Event.created_at.desc()).limit(limit).all()

@router.get("/sessions", response_model=list[SessionOut])
def sessions(db: DBSession = Depends(get_db)): return db.query(Session).order_by(Session.last_seen.desc()).all()

@router.get("/incidents", response_model=list[IncidentOut])
def incidents(db: DBSession = Depends(get_db)): return db.query(Incident).order_by(Incident.created_at.desc()).all()

@router.post("/incidents/{incident_id}/reports", response_model=ReportOut)
def report(incident_id: int, fmt: str = "markdown", db: DBSession = Depends(get_db)):
    try: return generate_report(db, incident_id, fmt)
    except ValueError as e: raise HTTPException(404, str(e))

@router.get("/reports", response_model=list[ReportOut])
def reports(db: DBSession = Depends(get_db)): return db.query(Report).order_by(Report.created_at.desc()).all()

@router.post("/responses", response_model=ResponseOut)
def response(payload: ResponseIn, db: DBSession = Depends(get_db)):
    try: return execute_response(db, payload.action_type, payload.target, payload.incident_id, payload.session_id)
    except ValueError as e: raise HTTPException(400, str(e))

@router.get("/responses", response_model=list[ResponseOut])
def responses(db: DBSession = Depends(get_db)): return db.query(ResponseAction).order_by(ResponseAction.created_at.desc()).all()
