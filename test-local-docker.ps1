# Build Docker image locally with frontend build args
# Reads values from env_dev.json

# Read from env_dev.json (you may need to adjust path)
$envData = Get-Content env_dev.json -Raw | ConvertFrom-Json

$env:VITE_CLERK_PUBLISHABLE_KEY = $envData.VITE_CLERK_PUBLISHABLE_KEY
$env:VITE_GDRIVE_CLIENT_ID = $envData.VITE_GDRIVE_CLIENT_ID
$env:VITE_GAPI_KEY = $envData.VITE_GAPI_KEY

docker build `
  --build-arg VITE_CLERK_PUBLISHABLE_KEY="$env:VITE_CLERK_PUBLISHABLE_KEY" `
  --build-arg VITE_GDRIVE_CLIENT_ID="$env:VITE_GDRIVE_CLIENT_ID" `
  --build-arg VITE_GAPI_KEY="$env:VITE_GAPI_KEY" `
  -t progressive-reader:local .

if ($LASTEXITCODE -ne 0) { throw "Local image build failed" }

# Mount the existing dev config read-only without creating another copy.
# Run locally
docker run --rm -p 127.0.0.1:8080:8080 `
  -v "${PWD}\env_dev.json:/secrets/env.json:ro" `
  -e APP_ENV=dev `
  progressive-reader:local

# After running, test these endpoints:
# http://localhost:8080/health
# http://localhost:8080/api/openai_key_configured
