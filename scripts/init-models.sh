#!/bin/bash
# Model initialization script for MindEase Ollama

set -e

echo "Installing curl and ca-certificates if not present..."
apt-get update && apt-get install -y curl ca-certificates || true

echo "🤖 MindEase Model Initialization"
echo "==============================="

# Set Ollama host
export OLLAMA_HOST=ollama:11434

# Default models if INIT_MODELS is not set
MODELS_TO_INIT=${INIT_MODELS:-"llama3.2,mistral"}

# Wait for Ollama to be ready
echo "⏳ Waiting for Ollama server to be ready..."
# Give extra time for network and DNS to be ready
sleep 30
max_attempts=30
attempt=0

while [ $attempt -lt $max_attempts ]; do
    response=$(curl -s http://${OLLAMA_HOST}/api/tags 2>/dev/null)
    if [ $? -eq 0 ] && echo "$response" | grep -q "models"; then
        echo "✅ Ollama server is ready!"
        break
    else
        echo "Ollama not ready, waiting... (attempt $((attempt + 1))/$max_attempts)"
        sleep 10
        attempt=$((attempt + 1))
    fi
done

if [ $attempt -eq $max_attempts ]; then
    echo "❌ Ollama server failed to become ready after $max_attempts attempts"
    exit 1
fi

# Function to pull a model
pull_model() {
    local model=$1
    echo "📦 Pulling model: $model"
    
    # Use the ollama command directly
    if /usr/bin/ollama pull "$model"; then
        echo "✅ Successfully pulled $model"
        return 0
    else
        echo "❌ Failed to pull $model"
        return 1
    fi
}

for model in $(echo $MODELS_TO_INIT | tr ',' ' '); do
    pull_model "$model"
done

echo "✅ All models initialized successfully!"
