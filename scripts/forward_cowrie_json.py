"""Tail Cowrie JSON logs and forward normalized events to ACIS backend."""
import argparse, json, os, time
from pathlib import Path
import requests

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")
API_KEY = os.getenv("ACIS_API_KEY", "dev-acis-key")

def normalize(record: dict) -> dict:
    src = record.get("src_ip", "unknown")
    eventid = record.get("eventid", "cowrie.unknown")
    return {"source_system":"cowrie", "event_type":eventid, "attacker_ip":src, "session_id":record.get("session", f"cowrie:{src}"), "raw":record, "normalized":{"username":record.get("username"), "password_length":len(record.get("password", "")) if record.get("password") else None, "command":record.get("input"), "success":record.get("success")}}

def follow(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.touch(exist_ok=True)
    with path.open() as fh:
        fh.seek(0, 2)
        while True:
            line = fh.readline()
            if not line:
                time.sleep(0.5); continue
            yield line

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", default="honeypots/cowrie/output/cowrie.json")
    args = ap.parse_args()
    for line in follow(Path(args.file)):
        try:
            payload = normalize(json.loads(line))
            r = requests.post(f"{BACKEND_URL}/api/events", json=payload, headers={"X-ACIS-Key": API_KEY}, timeout=3)
            print(r.status_code, payload["event_type"], payload["attacker_ip"])
        except Exception as exc:
            print("forward-error", exc)

if __name__ == "__main__":
    main()
