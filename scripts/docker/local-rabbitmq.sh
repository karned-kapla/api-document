#!/bin/bash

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

cd ../../ || exit 1

docker run --rm -it \
  -e LOG_LEVEL=debug \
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
  -v "$(pwd):/app" \
  --network=cense-network \
  --name document-service-rabbitmq \
  document-service:latest \
  python main_rabbitmq.py

