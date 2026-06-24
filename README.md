# ACIS-MVP — Autonomous Cyber Immune System

ACIS-MVP is a defensive deception prototype: an attacker appears to compromise SSH or an internal web admin portal, but all activity remains inside controlled honeypots. Telemetry is normalized, scored, correlated into incidents, reported, and optionally contained with safe response actions.

## Architecture

- **Backend:** FastAPI + SQLAlchemy collector, detection, reporting, response APIs.
- **Data:** PostgreSQL persistence and Redis-ready service composition.
- **Honeypots:** Cowrie SSH container and custom fake admin web portal.
- **Detection:** Rule scoring plus lightweight TF-IDF classifier stubs.
- **Dashboard:** Streamlit SOC console.

## Run locally

```bash
cp .env.example .env
docker compose --env-file .env up --build
```

Services: backend `http://localhost:8000/docs`, fake web `http://localhost:8080`, dashboard `http://localhost:8501`, Cowrie SSH `localhost:2222`.

## Demo

```bash
python scripts/simulate_web_attack.py
python scripts/simulate_ssh_attack.py
python scripts/seed_data.py
```

Then open the dashboard and generate a report for an incident.

## Safety

This project intentionally avoids offensive counterattack behavior. Response actions are defensive simulations: blocklist entries, session quarantine state, incident severity marking, and alert workflow records.

## Resume description

Built a Dockerized deception-driven cyber defense MVP with FastAPI telemetry ingestion, Cowrie and fake web honeypot integrations, SQLAlchemy incident correlation, ML-assisted threat scoring, safe response automation, Markdown/JSON incident reporting, and a Streamlit analyst dashboard.

## Cowrie forwarding

Docker Compose includes a `cowrie-forwarder` service that tails `honeypots/cowrie/output/cowrie.json`, normalizes Cowrie JSON events, and posts them to `/api/events`. You can also run it manually:

```bash
BACKEND_URL=http://localhost:8000 python scripts/forward_cowrie_json.py --file honeypots/cowrie/output/cowrie.json
```

## Database migrations

The backend can initialize tables automatically for a demo, and an Alembic baseline migration is included for production-style schema management:

```bash
cd backend
DATABASE_URL=postgresql+psycopg2://acis:acis_password@localhost:5432/acis alembic upgrade head
```
