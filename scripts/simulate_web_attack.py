import os, requests
BASE=os.getenv("WEB_URL","http://localhost:8080")
s=requests.Session()
for i in range(12): s.post(f"{BASE}/login", data={"username":"admin","password":f"guess{i}"})
for path in ["/admin", "/backups", "/download/.env", "/download/prod-db-backup.sql.gz?q=' OR 1=1 --"]: print(s.get(BASE+path).status_code, path)
print(s.post(f"{BASE}/upload", files={"file":("shell.php", b"demo", "text/plain")}).text)
