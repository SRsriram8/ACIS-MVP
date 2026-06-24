import re
from collections import Counter
from app.schemas import ScoreResult

SUSPICIOUS_COMMANDS = ["wget", "curl", "chmod +x", " nc ", "bash -i", "python -c", "sh -i", "/bin/sh", "base64 -d"]
SENSITIVE_PATHS = ["/etc/passwd", ".env", "/admin", "backup", "dump", "config", "wp-admin"]
SQLI = [r"('|\")\s*or\s+\d=\d", r"union\s+select", r"--", r"sleep\s*\(", r"information_schema"]
UPLOADS = ["shell.php", "payload.sh", "reverse.sh", "webshell", ".jsp", ".aspx"]

def severity(score: float) -> str:
    if score >= 80: return "critical"
    if score >= 50: return "high"
    if score >= 25: return "medium"
    return "low"

def recommended(score: float) -> str:
    if score >= 80: return "block_ip_and_quarantine"
    if score >= 50: return "quarantine_session"
    if score >= 25: return "generate_alert"
    return "monitor"

def score_events(events: list[dict], ml_label: str = "unknown", ml_confidence: float = 0.0) -> ScoreResult:
    score = 0.0; reasons: list[str] = []
    failed = sum(1 for e in events if e.get("event_type") in {"login_failed", "cowrie.login.failed"})
    if failed > 10:
        score += 20; reasons.append(f"brute force pattern: {failed} failed logins")
    text = "\n".join(str(e.get("normalized", {})) + str(e.get("raw", {})) for e in events).lower()
    for cmd in SUSPICIOUS_COMMANDS:
        if cmd.strip() in text:
            score += 15; reasons.append(f"suspicious command or payload token observed: {cmd.strip()}")
    for path in SENSITIVE_PATHS:
        if path in text:
            score += 10; reasons.append(f"sensitive route/file access observed: {path}")
    for pattern in SQLI:
        if re.search(pattern, text):
            score += 20; reasons.append(f"SQL injection pattern matched: {pattern}")
    for name in UPLOADS:
        if name in text:
            score += 20; reasons.append(f"suspicious upload or filename observed: {name}")
    counts = Counter(e.get("event_type") for e in events)
    if counts.get("command", 0) + counts.get("cowrie.command.input", 0) >= 5:
        score += 15; reasons.append("interactive post-compromise command exploration")
    if ml_label == "malicious" and ml_confidence >= 0.6:
        score += 20; reasons.append(f"ML classifier labeled activity malicious ({ml_confidence:.2f})")
    score = min(score, 100)
    return ScoreResult(score=score, severity=severity(score), reasons=sorted(set(reasons)) or ["no high-confidence malicious behavior yet"], recommended_response=recommended(score), ml_label=ml_label, ml_confidence=ml_confidence)
