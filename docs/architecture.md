# Architecture

## Phase 1: Structure and data design

Events from deception systems enter `/api/events`, are normalized into `events`, correlated by `session_id`, and summarized into `sessions`, `attacker_profiles`, and `incidents`.

## Event flow

1. Fake web or Cowrie emits an event.
2. Backend stores raw and normalized telemetry.
3. Detection evaluates historical session events.
4. Risk score and severity update the session.
5. Incidents are created above threshold.
6. Reports and response actions can be triggered by analysts.

## Schema overview

- `attacker_profiles`: first/last seen and reputation by IP.
- `sessions`: source, attacker IP, status, risk score, severity.
- `events`: raw and normalized event JSON.
- `incidents`: severity, score, reasons, recommended response.
- `responses`: safe defensive action audit trail.
- `reports`: generated JSON/Markdown report artifacts.

## Live fanout

After event persistence and scoring, the backend publishes a best-effort JSON notification to Redis channel `acis.events`. Redis failure is intentionally non-fatal so telemetry ingestion remains durable through PostgreSQL.

## Cowrie forwarding

Cowrie writes JSON logs to `honeypots/cowrie/output/cowrie.json`. The `cowrie-forwarder` service tails that file, removes no evidence, normalizes records, and sends the resulting schema to the backend ingestion API.
