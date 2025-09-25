# Multi-stage Dockerfile for MindEase - Combined Backend & Frontend
FROM node:18-alpine as frontend-builder

# Set working directory for frontend
WORKDIR /app/frontend

# Copy frontend package files
COPY frontend/package*.json ./
RUN npm ci --only=production

# Copy frontend source and build
COPY frontend/ ./
RUN npm run build

# Backend stage with Python
FROM python:3.11-slim as backend-base

# Install system dependencies for audio processing and nginx
RUN apt-get update && apt-get install -y \
    ffmpeg \
    portaudio19-dev \
    python3-pyaudio \
    curl \
    git \
    build-essential \
    nginx \
    supervisor \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/* /tmp/* /var/tmp/*

# Create application user
RUN useradd -m -u 1000 mindease

# Set working directory
WORKDIR /app

# Copy backend requirements and install Python dependencies
COPY backend/requirements.txt ./backend/
RUN pip install --no-cache-dir -r backend/requirements.txt \
    && pip cache purge

# Install additional dependencies that might be missing
RUN pip install --no-cache-dir httpx aiofiles gtts openai-whisper pydantic-settings \
    && pip cache purge

# Copy backend source
COPY backend/ ./backend/

# Copy built frontend from previous stage
COPY --from=frontend-builder /app/frontend/build ./frontend/build

# Create necessary directories with proper permissions
RUN mkdir -p backend/uploads \
    && mkdir -p logs \
    && mkdir -p data \
    && mkdir -p /var/log/supervisor \
    && mkdir -p /var/log/nginx \
    && chown -R mindease:mindease /app \
    && chown -R mindease:mindease /var/log/supervisor

# Copy Docker configuration files
COPY docker/nginx.conf /etc/nginx/nginx.conf
COPY docker/supervisord.conf /etc/supervisor/conf.d/supervisord.conf
COPY docker/start.sh /start.sh
COPY docker/healthcheck.py /healthcheck.py

# Make scripts executable
RUN chmod +x /start.sh /healthcheck.py

# Expose ports
EXPOSE 80 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
  CMD python /healthcheck.py

# Start services using supervisor
CMD ["/start.sh"]
