import json
from pathlib import Path
from sqlalchemy.orm import Session as DBSession
from app.config import settings
from app.models import Event, Incident, Report, ResponseAction

MITRE = {"brute force":"T1110", "command":"T1059", "wget":"T1105", "curl":"T1105", "sql":"T1190", "persistence":"TA0003"}

def mitre_tags(reasons: list[str]) -> list[str]:
    blob = " ".join(reasons).lower()
    return sorted({v for k, v in MITRE.items() if k in blob})

def generate_report(db: DBSession, incident_id: int, fmt: str = "markdown") -> Report:
    inc = db.get(Incident, incident_id)
    if not inc: raise ValueError("incident not found")
    events = db.query(Event).filter_by(session_id=inc.session_id).order_by(Event.created_at).all()
    responses = db.query(ResponseAction).filter((ResponseAction.incident_id == incident_id) | (ResponseAction.session_id == inc.session_id)).all()
    data = {"incident_id": inc.id, "source_system": inc.source_system, "attacker_ip": inc.attacker_ip, "session_id": inc.session_id, "severity": inc.severity, "score": inc.score, "status": inc.status, "reasons": inc.reasons, "mitre_attack": mitre_tags(inc.reasons), "timeline": [{"time": e.created_at.isoformat(), "type": e.event_type, "data": e.normalized} for e in events], "responses": [{"action": r.action_type, "target": r.target, "status": r.status} for r in responses], "recommended_next_steps": ["Preserve honeypot telemetry", "Review source IP reputation", "Keep production systems segmented", inc.recommended_response]}
    outdir = Path(settings.report_dir); outdir.mkdir(parents=True, exist_ok=True)
    if fmt == "json":
        content = json.dumps(data, indent=2); suffix = "json"
    else:
        lines = [f"# ACIS Incident Report #{inc.id}", "", f"**Severity:** {inc.severity} ({inc.score}/100)", f"**Attacker IP:** {inc.attacker_ip}", f"**Session:** {inc.session_id}", "", "## Findings", *[f"- {r}" for r in inc.reasons], "", "## MITRE ATT&CK", *[f"- {t}" for t in data['mitre_attack']], "", "## Timeline", *[f"- {x['time']} `{x['type']}` {x['data']}" for x in data['timeline']], "", "## Response", *[f"- {r['action']} -> {r['target']} ({r['status']})" for r in data['responses']], "", "## Recommended Next Steps", *[f"- {s}" for s in data['recommended_next_steps']]]
        content = "\n".join(lines); suffix = "md"
    path = outdir / f"incident_{inc.id}.{suffix}"
    path.write_text(content)
    report = Report(incident_id=inc.id, format=fmt, path=str(path), content=content)
    db.add(report); db.commit(); db.refresh(report); return report
