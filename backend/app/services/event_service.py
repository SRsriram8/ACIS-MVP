from datetime import datetime
from sqlalchemy.orm import Session as DBSession
from app.models import AttackerProfile, Event, Incident, Session
from app.schemas import EventIn
from app.detection.ml_inference import classify_text
from app.detection.rules import score_events
from app.services.live_stream import publish_event

def ingest_event(db: DBSession, payload: EventIn) -> tuple[Event, object, Incident | None]:
    sid = payload.session_id or f"{payload.source_system}:{payload.attacker_ip}"
    sess = db.get(Session, sid)
    if not sess:
        sess = Session(id=sid, attacker_ip=payload.attacker_ip, source_system=payload.source_system)
        db.add(sess)
    sess.last_seen = datetime.utcnow()
    profile = db.query(AttackerProfile).filter_by(ip_address=payload.attacker_ip).first() or AttackerProfile(ip_address=payload.attacker_ip)
    profile.last_seen = datetime.utcnow(); db.add(profile)
    event = Event(session_id=sid, source_system=payload.source_system, event_type=payload.event_type, attacker_ip=payload.attacker_ip, raw=payload.raw, normalized=payload.normalized)
    db.add(event); db.flush()
    rows = db.query(Event).filter_by(session_id=sid).order_by(Event.created_at).all()
    text = " ".join(str(r.normalized) + str(r.raw) for r in rows)
    label, conf = classify_text(text)
    score = score_events([{"event_type": r.event_type, "normalized": r.normalized, "raw": r.raw} for r in rows], label, conf)
    sess.risk_score = score.score; sess.severity = score.severity
    incident = None
    if score.score >= 25:
        incident = db.query(Incident).filter_by(session_id=sid, status="open").first()
        summary = f"{score.severity.title()} deception interaction from {payload.attacker_ip} against {payload.source_system}."
        if incident:
            incident.score = score.score; incident.severity = score.severity; incident.reasons = score.reasons; incident.recommended_response = score.recommended_response; incident.summary = summary; incident.updated_at = datetime.utcnow()
        else:
            incident = Incident(session_id=sid, attacker_ip=payload.attacker_ip, source_system=payload.source_system, severity=score.severity, score=score.score, title="Suspicious activity in deception environment", summary=summary, reasons=score.reasons, recommended_response=score.recommended_response)
            db.add(incident)
    db.commit(); db.refresh(event)
    publish_event({"event_id": event.id, "session_id": sid, "attacker_ip": payload.attacker_ip, "event_type": payload.event_type, "score": score.score, "severity": score.severity})
    return event, score, incident
