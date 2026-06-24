import os, uuid
from fastapi import FastAPI, File, Form, Request, UploadFile
from fastapi.responses import HTMLResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import httpx

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")
API_KEY = os.getenv("ACIS_API_KEY", "dev-acis-key")
app = FastAPI(title="Internal Admin Portal")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

def ip(req: Request) -> str: return req.headers.get("x-forwarded-for", req.client.host if req.client else "unknown").split(",")[0]
async def emit(req: Request, event_type: str, data: dict):
    payload = {"source_system":"fake_web", "event_type":event_type, "attacker_ip":ip(req), "session_id":req.cookies.get("ACISSESS") or f"web-{ip(req)}", "raw":{"headers":dict(req.headers), "url":str(req.url)}, "normalized":data}
    try:
        async with httpx.AsyncClient(timeout=2) as client:
            await client.post(f"{BACKEND_URL}/api/events", json=payload, headers={"X-ACIS-Key": API_KEY})
    except Exception:
        pass

@app.middleware("http")
async def log_request(req: Request, call_next):
    resp = await call_next(req)
    if req.url.path not in {"/static/style.css"}:
        await emit(req, "http_request", {"method":req.method, "path":req.url.path, "query":str(req.url.query), "user_agent":req.headers.get("user-agent", "")})
    if "ACISSESS" not in req.cookies: resp.set_cookie("ACISSESS", str(uuid.uuid4()), httponly=True)
    return resp

@app.get("/", response_class=HTMLResponse)
def login(req: Request): return templates.TemplateResponse("login.html", {"request":req})

@app.post("/login", response_class=HTMLResponse)
async def do_login(req: Request, username: str = Form(...), password: str = Form(...)):
    await emit(req, "login_failed", {"username":username, "password_length":len(password)})
    return templates.TemplateResponse("admin.html", {"request":req, "user":username, "warning":"Limited maintenance mode enabled"})

@app.get("/admin", response_class=HTMLResponse)
async def admin(req: Request): return templates.TemplateResponse("admin.html", {"request":req, "user":"admin", "warning":"Replication lag detected"})
@app.get("/users", response_class=HTMLResponse)
def users(req: Request): return templates.TemplateResponse("users.html", {"request":req})
@app.get("/backups", response_class=HTMLResponse)
def backups(req: Request): return templates.TemplateResponse("backups.html", {"request":req})
@app.get("/settings", response_class=HTMLResponse)
def settings(req: Request): return templates.TemplateResponse("settings.html", {"request":req})
@app.get("/download/{name}")
async def download(req: Request, name: str):
    await emit(req, "file_download", {"filename":name})
    return PlainTextResponse(f"FAKE ACIS DECEPTION FILE: {name}\nNo production secret is present.\n")
@app.post("/upload")
async def upload(req: Request, file: UploadFile = File(...)):
    await emit(req, "file_upload", {"filename":file.filename, "content_type":file.content_type})
    return {"status":"queued", "filename":file.filename}
