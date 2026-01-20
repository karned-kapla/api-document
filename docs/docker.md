# Variables d'environnement Docker — document-service

Ce document liste les variables d'environnement pour lancer les images Docker `document-service`.

IMPORTANT
- Par conception, certaines variables sensibles ont été retirées du `Dockerfile` et doivent être fournies au moment du lancement du conteneur. 
- Ne commitez jamais de secrets dans le code ou dans une image Docker.
- Ce projet n'utilise pas de fichier `.env` par défaut. 
- Fournissez les variables via l'environnement shell ou via votre système de secrets.

## Variables d'environnement dans le shell
Pour que les variables soient disponibles à chaque ouverture de terminal, ajoutez-les à votre fichier de configuration shell (par exemple ~/.bashrc, ~/.bash_profile ou ~/.zshrc).

```shell
vim ~/.bashrc

export RABBITMQ_USER="mon_utilisateur"
export RABBITMQ_PASSWORD="mon_mot_de_passe"
export RABBITMQ_ROUTING_KEY_COMMANDS="ma_routing_key_commands"
export RABBITMQ_ROUTING_KEY_EVENTS="ma_routing_key_events"
export RABBITMQ_HOST="mon_host"
export RABBITMQ_PORT="mon_port"
export RABBITMQ_VHOST="mon_vhost"
export RABBITMQ_EXCHANGE_NAME="mon_exchange"
export RABBITMQ_QUEUE_COMMANDS="ma_queue_commands"
export RABBITMQ_QUEUE_EVENTS="ma_queue_events"
export RABBITMQ_QUEUE_DLQ="ma_queue_dlq"

source ~/.bashrc
```

## charger les variables depuis un fichier .env

```env title=".env.document-service"
RABBITMQ_USER=mon_utilisateur
RABBITMQ_PASSWORD=mon_mot_de_passe
RABBITMQ_ROUTING_KEY_COMMANDS=ma_routing_key_commands
RABBITMQ_ROUTING_KEY_EVENTS=ma_routing_key_events
RABBITMQ_HOST=mon_host
RABBITMQ_PORT=mon_port
RABBITMQ_VHOST=mon_vhost
RABBITMQ_EXCHANGE_NAME=mon_exchange
RABBITMQ_QUEUE_COMMANDS=ma_queue_commands
RABBITMQ_QUEUE_EVENTS=ma_queue_events
RABBITMQ_QUEUE_DLQ=ma_queue_dlq
```

```shell
set -a && source .env.document-service && set +a
```

## Variables optionnelles avec valeurs par défaut

Le `Dockerfile` définit des valeurs par défaut pour les variables suivantes. Vous pouvez les surcharger si nécessaire.

### Configuration RabbitMQ

- `RABBITMQ_PREFETCH_COUNT` (défaut: `1`) — Nombre de messages à précharger par le consumer
- `RABBITMQ_CONNECTION_TIMEOUT` (défaut: `30`) — Délai d'attente de connexion en secondes
- `RABBITMQ_HEARTBEAT` (défaut: `60`) — Intervalle de heartbeat en secondes
- `RABBITMQ_AUTO_RECONNECT` (défaut: `true`) — Active la reconnexion automatique en cas de perte de connexion
- `RABBITMQ_RECONNECT_DELAY` (défaut: `5`) — Délai en secondes avant une tentative de reconnexion

### Configuration API

- `API_HOST` (défaut: `0.0.0.0`) — Adresse d'écoute du serveur API
- `API_PORT` (défaut: `8000`) — Port d'écoute du serveur API
- `API_RELOAD` (défaut: `true`) — Active le rechargement automatique en mode développement

### Configuration des logs

- `LOG_LEVEL` (défaut: `info`) — Niveau de log (debug, info, warning, error, critical)
- `USE_COLORED_LOGS` (défaut: `true`) — Active la coloration des logs
- `INCLUDE_TIMESTAMP` (défaut: `true`) — Inclut le timestamp dans les logs

