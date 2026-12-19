#!/usr/bin/env bash
set +x
set -euo pipefail
umask 077

gcloud secrets describe PR-app-config --project="$PROJECT_ID" >/dev/null
