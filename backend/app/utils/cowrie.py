def normalize_cowrie(record: dict) -> dict:
    eventid = record.get("eventid", "cowrie.unknown")
    return {"source_system":"cowrie", "event_type":eventid, "attacker_ip":record.get("src_ip", "unknown"), "session_id":record.get("session", f"cowrie:{record.get('src_ip','unknown')}"), "raw":record, "normalized":{"command":record.get("input"), "username":record.get("username"), "success":record.get("success")}}
