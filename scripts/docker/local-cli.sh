#!/bin/bash

cd ../../ || exit 1

docker run --rm -it \
  -e LOG_LEVEL=debug \
  -e USE_COLORED_LOGS=true \
  -e INCLUDE_TIMESTAMP=true \
  -v "$(pwd):/app" \
  --network=cense-network \
  --name document-service-cli \
  document-service:latest \
  python main_cli.py --help
