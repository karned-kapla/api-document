#!/bin/bash

if [ -f .env.document-service ]; then
  set -a
  source .env.document-service
  set +a
else
  echo "Warning: .env.document-service not found; continuing with existing environment variables."
fi

REQUIRED_VARS=(
  "RABBITMQ_USER"
  "RABBITMQ_PASSWORD"
  "RABBITMQ_ROUTING_KEY_COMMANDS"
  "RABBITMQ_ROUTING_KEY_EVENTS"
  "RABBITMQ_HOST"
  "RABBITMQ_PORT"
  "RABBITMQ_VHOST"
  "RABBITMQ_EXCHANGE_NAME"
  "RABBITMQ_QUEUE_COMMANDS"
  "RABBITMQ_QUEUE_EVENTS"
  "RABBITMQ_QUEUE_DLQ"
)

MISSING_VARS=()

for var in "${REQUIRED_VARS[@]}"; do
  if [ -z "${!var}" ]; then
    MISSING_VARS+=("$var")
  fi
done

if [ ${#MISSING_VARS[@]} -gt 0 ]; then
  echo "Les variables d'environnement suivantes sont manquantes :"
  for missing_var in "${MISSING_VARS[@]}"; do
    echo "- $missing_var"
  done
  echo "Veuillez définir ces variables avant d'exécuter le script."
  exit 1
fi

# Remove existing container if it exists
docker rm -f document-service-rabbitmq 2>/dev/null || true

docker run -d \
  --restart unless-stopped \
  -e LOG_LEVEL=info \
  -e USE_COLORED_LOGS=true \
  -e INCLUDE_TIMESTAMP=true \
  -e RABBITMQ_USER="$RABBITMQ_USER" \
  -e RABBITMQ_PASSWORD="$RABBITMQ_PASSWORD" \
  -e RABBITMQ_ROUTING_KEY_COMMANDS="$RABBITMQ_ROUTING_KEY_COMMANDS" \
  -e RABBITMQ_ROUTING_KEY_EVENTS="$RABBITMQ_ROUTING_KEY_EVENTS" \
  -e RABBITMQ_HOST="$RABBITMQ_HOST" \
  -e RABBITMQ_PORT="$RABBITMQ_PORT" \
  -e RABBITMQ_VHOST="$RABBITMQ_VHOST" \
  -e RABBITMQ_EXCHANGE_NAME="$RABBITMQ_EXCHANGE_NAME" \
  -e RABBITMQ_QUEUE_COMMANDS="$RABBITMQ_QUEUE_COMMANDS" \
  -e RABBITMQ_QUEUE_EVENTS="$RABBITMQ_QUEUE_EVENTS" \
  -e RABBITMQ_QUEUE_DLQ="$RABBITMQ_QUEUE_DLQ" \
  -v "$(pwd)/assets:/app/assets:ro" \
  -v "$(pwd)/artefacts:/app/artefacts" \
  --name document-service-rabbitmq \
  document-service:latest \
  python main_rabbitmq.py

echo "RabbitMQ worker démarré en détaché"
echo "Logs: docker logs -f document-service-rabbitmq"
echo "Stop: docker stop document-service-rabbitmq"
