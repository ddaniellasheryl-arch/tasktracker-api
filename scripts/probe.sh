#!/usr/bin/env bash
# Probe the API every 0.2 s: time, HTTP status, version, pod.
# Usage: scripts/probe.sh [URL]        (Ctrl-C to stop)
set -u
URL="${1:-http://tasktracker.local/health}"
while true; do
  body=$(curl -s -m 2 -w ' %{http_code}' "$URL") || body="- 000"
  code=${body##* }
  info=$(jq -r '"\(.version) \(.pod // "-")"' <<<"${body% *}" 2>/dev/null)
  printf '%s %s %s\n' "$(date +%T)" "$code" "${info:--}"
  sleep 0.2
done
