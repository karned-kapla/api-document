#!/bin/bash

docker run --rm \
  -e LOG_LEVEL=info \
  -e USE_COLORED_LOGS=true \
  -e INCLUDE_TIMESTAMP=true \
  -v "$(pwd)/assets:/app/assets:ro" \
  -v "$(pwd)/artefacts:/app/artefacts" \
  --name document-service-cli \
  document-service:latest \
  python main_cli.py

