# Threat Model

ACIS-MVP assumes the public-facing deception services are intentionally exposed in a lab. Production systems are out of scope and must remain segmented. The fake admin portal contains no real secrets. Safe response actions write local state only and do not attack or exploit external hosts.
