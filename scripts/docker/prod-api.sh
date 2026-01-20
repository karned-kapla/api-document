#!/bin/bash
set -euo pipefail

# Remove existing container if it exists
docker rm -f document-service-api 2>/dev/null || true

docker run -d \
  --restart unless-stopped \
  -e API_HOST=0.0.0.0 \
  -e API_PORT=8000 \
  -e API_RELOAD=false \
  -e LOG_LEVEL=info \
  -e USE_COLORED_LOGS=true \
  -e INCLUDE_TIMESTAMP=true \
  -v "$(pwd)/assets:/app/assets:ro" \
  -v "$(pwd)/artefacts:/app/artefacts" \
  --name document-service-api \
  document-service:latest \
  python main_fastapi.py

echo "API démarrée en mode production (détaché)"
echo "Logs: docker logs -f document-service-api"
echo "Stop: docker stop document-service-api"

