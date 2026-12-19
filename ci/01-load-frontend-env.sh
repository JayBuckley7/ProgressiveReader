#!/usr/bin/env bash
set +x
set -euo pipefail
umask 077

# Only these browser-visible identifiers may enter the build context.
gcloud secrets versions access latest --secret=PR-app-config --project="$PROJECT_ID" |
python3 -c '
import json, sys
from pathlib import Path
try:
    config = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
    fields = {
        "VITE_CLERK_PUBLISHABLE_KEY": ("vite_clerk_key.txt", "pk_"),
        "VITE_GDRIVE_CLIENT_ID": ("vite_gdrive_client.txt", ""),
        "VITE_GAPI_KEY": ("vite_gapi_key.txt", "AIza"),
    }
    for key, (filename, prefix) in fields.items():
        value = config[key]
        if not isinstance(value, str) or not value.startswith(prefix) or not value.isprintable() or not value:
            sys.exit("Invalid browser configuration")
        if key == "VITE_GDRIVE_CLIENT_ID" and not value.endswith(".apps.googleusercontent.com"):
            sys.exit("Invalid browser client ID")
        with (Path("/workspace") / filename).open("x") as out:
            out.write(value)
except (ValueError, KeyError, TypeError, RecursionError):
    sys.exit("Invalid configuration")
'
