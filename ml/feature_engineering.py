from math import log2

def route_entropy(paths: list[str]) -> float:
    if not paths: return 0.0
    counts = {p: paths.count(p) for p in set(paths)}
    total = len(paths)
    return -sum((c/total)*log2(c/total) for c in counts.values())

def session_features(events: list[dict]) -> list[float]:
    failed = sum(e.get("event_type") == "login_failed" for e in events)
    commands = sum("command" in e.get("event_type", "") for e in events)
    downloads = sum(e.get("event_type") == "file_download" for e in events)
    sensitive = sum(any(x in str(e).lower() for x in ["/etc/passwd", ".env", "backup", "config"]) for e in events)
    paths = [e.get("normalized", {}).get("path", "") for e in events if e.get("normalized", {}).get("path")]
    return [failed, commands, downloads, sensitive, route_entropy(paths)]
