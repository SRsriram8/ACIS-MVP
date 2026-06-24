#!/usr/bin/env bash
set -euo pipefail
IP="${1:?usage: block_ip.sh IP}"
FILE="${BLOCKLIST_FILE:-./data/blocklist.txt}"
mkdir -p "$(dirname "$FILE")"
grep -qxF "$IP" "$FILE" 2>/dev/null || echo "$IP" >> "$FILE"
echo "Simulated defensive blocklisted IP: $IP in $FILE"
