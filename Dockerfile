# Stage 1: Builder
FROM python:3.13-slim as builder

WORKDIR /app

# Install dependencies in a virtual environment
COPY requirements.txt .
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Stage 2: Runtime
FROM python:3.13-slim

WORKDIR /app

# Copy virtual environment from builder
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Create a non-root user
RUN groupadd -r appuser && \
    useradd -r -g appuser -u 1001 -m -s /bin/bash appuser && \
    chown -R appuser:appuser /app

# Copy application code
COPY --chown=appuser:appuser . .

# Switch to non-root user
USER appuser

# Environment variables
ENV API_HOST=0.0.0.0
ENV API_PORT=8000
ENV API_RELOAD=true

ENV RABBITMQ_PREFETCH_COUNT=1
ENV RABBITMQ_CONNECTION_TIMEOUT=30
ENV RABBITMQ_HEARTBEAT=60
ENV RABBITMQ_AUTO_RECONNECT=true
ENV RABBITMQ_RECONNECT_DELAY=5

ENV LOG_LEVEL=info
ENV USE_COLORED_LOGS=true
ENV INCLUDE_TIMESTAMP=true

EXPOSE 8000