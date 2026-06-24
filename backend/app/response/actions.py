from pathlib import Path
from sqlalchemy.orm import Session as DBSession
from app.config import settings
from app.models import ResponseAction, Session

def execute_response(db: DBSession, action_type: str, target: str, incident_id: int | None = None, session_id: str | None = None) -> ResponseAction:
    details = {"safe_defensive_only": True}
    if action_type == "block_ip":
        path = Path(settings.blocklist_file); path.parent.mkdir(parents=True, exist_ok=True)
        existing = set(path.read_text().splitlines()) if path.exists() else set()
        existing.add(target); path.write_text("\n".join(sorted(existing)) + "\n")
        details["blocklist_file"] = str(path)
    elif action_type == "quarantine_session" and session_id:
        sess = db.get(Session, session_id)
        if sess: sess.status = "quarantined"
    elif action_type not in {"mark_critical", "generate_alert", "simulate_isolation", "quarantine_session"}:
        raise ValueError("unsupported safe response action")
    action = ResponseAction(incident_id=incident_id, session_id=session_id, action_type=action_type, target=target, details=details)
    db.add(action); db.commit(); db.refresh(action); return action
