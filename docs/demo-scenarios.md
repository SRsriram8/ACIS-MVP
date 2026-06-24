# Demo Scenarios

## Fake web path

Run `python scripts/simulate_web_attack.py` to create failed logins, backup downloads, SQLi-like query strings, and a suspicious upload against the fake admin portal.

## SSH path

Run `python scripts/simulate_ssh_attack.py` to emulate Cowrie command telemetry forwarding to ACIS.

## Analyst workflow

Open Streamlit, review incident severity, generate a Markdown report, and optionally call `/api/responses` with `block_ip` or `quarantine_session`.
