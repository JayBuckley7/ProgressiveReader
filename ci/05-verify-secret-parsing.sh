#!/usr/bin/env bash
set +x
set -euo pipefail
umask 077

# Keep the payload off disk and out of parser diagnostics.
gcloud secrets versions access latest --secret=PR-app-config --project="$PROJECT_ID" |
python3 -c '
import json, sys
try:
    config = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
    required = ("CLERK_SECRET_KEY", "VITE_CLERK_PUBLISHABLE_KEY", "GOOGLE_APPLICATION_CREDENTIALS_JSON")
    if not isinstance(config, dict) or not all(config.get(k) for k in required):
        sys.exit("Missing required configuration")
except (ValueError, RecursionError):
    sys.exit("Invalid configuration")
'
