#!/bin/bash
# Startup script for MindEase Docker container

set -e

echo "🚀 Starting MindEase Application..."

# Create log directory
mkdir -p /app/logs
mkdir -p /var/log/supervisor
mkdir -p /var/log/nginx

# Create data directory
mkdir -p /app/data

# Set proper permissions
chown -R mindease:mindease /app/logs
chown -R mindease:mindease /app/data
chown -R mindease:mindease /app/backend/uploads

# Wait for Ollama to be ready
echo "⏳ Waiting for Ollama to be ready..."
timeout=60
counter=0
until curl -f http://ollama:11434/api/tags 2>/dev/null; do
    echo "Ollama not ready, waiting... ($counter/$timeout)"
    sleep 5
    counter=$((counter + 5))
    if [ $counter -ge $timeout ]; then
        echo "⚠️ Ollama timeout reached, continuing anyway..."
        break
    fi
done

if curl -f http://ollama:11434/api/tags 2>/dev/null; then
    echo "✅ Ollama is ready!"
else
    echo "⚠️ Ollama not responsive, but continuing..."
fi

# Test Python environment
echo "🐍 Testing Python environment..."
cd /app/backend
python -c "import sys; print(f'Python: {sys.version}')"

# Test imports
echo "📦 Testing critical imports..."
python -c "
try:
    import fastapi
    print('✅ FastAPI imported successfully')
except ImportError as e:
    print(f'❌ FastAPI import failed: {e}')

try:
    import uvicorn
    print('✅ Uvicorn imported successfully')
except ImportError as e:
    print(f'❌ Uvicorn import failed: {e}')

try:
    from config import settings
    print('✅ Config imported successfully')
except ImportError as e:
    print(f'❌ Config import failed: {e}')

try:
    from simple_ai_models import model_manager
    print('✅ Simple AI models imported successfully')
except ImportError as e:
    print(f'❌ Simple AI models import failed: {e}')
    try:
        from ollama_ai_models import model_manager
        print('✅ Ollama AI models imported successfully')
    except ImportError as e2:
        print(f'❌ Ollama AI models import failed: {e2}')
"

# Start services with supervisor
echo "🎯 Starting services..."
exec /usr/bin/supervisord -c /etc/supervisor/conf.d/supervisord.conf
