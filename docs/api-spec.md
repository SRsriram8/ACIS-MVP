# API Spec

- `GET /api/health` health probe.
- `POST /api/events` ingest deception telemetry.
- `GET /api/events` list recent events.
- `GET /api/sessions` list attacker sessions.
- `GET /api/incidents` list incidents.
- `POST /api/incidents/{id}/reports?fmt=markdown|json` generate report.
- `GET /api/reports` list reports.
- `POST /api/responses` execute safe response action.
- `GET /api/responses` list response audit records.
