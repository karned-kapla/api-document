#!/bin/bash

clear
cd ../../ || exit 1

read -r -p "📌 Port local (défaut: 8000): " PORT
PORT=${PORT:-8000}

echo "API démarrée en mode développement local sur http://localhost:$PORT"
echo "Accéder à la documentation de l'API (swagger) : http://localhost:$PORT/docs"
echo "Accéder à la documentation de l'API (redoc) : http://localhost:$PORT/redoc"
echo "Le terminal affiche les logs de l'API (si console_logger) est utilisé !"
echo "CTRL + C pour arrêter l'API."

docker run --rm -it \
  -p "$PORT":8000 \
  -e API_HOST=0.0.0.0 \
  -e API_PORT=8000 \
  -e API_RELOAD=true \
  -e LOG_LEVEL=debug \
  -e USE_COLORED_LOGS=true \
  -e INCLUDE_TIMESTAMP=true \
  -v "$(pwd):/app" \
  --network=cense-network \
  --name document-service-api \
  document-service:latest \
  python main_fastapi.py
