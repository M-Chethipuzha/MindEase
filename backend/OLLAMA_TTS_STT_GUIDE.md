# MindEase Ollama TTS/STT Integration Guide

## Overview

MindEase now supports a comprehensive AI stack with Ollama integration for:

- **LLM**: Local language models for conversational AI
- **TTS**: Text-to-Speech using gTTS and future Ollama models
- **STT**: Speech-to-Text using Whisper and future Ollama models

## Supported Models

### Large Language Models (LLM)

#### Recommended for Mental Health

| Model         | Size  | Best For                       | Memory Required |
| ------------- | ----- | ------------------------------ | --------------- |
| `llama3.2`    | 2.0GB | Balanced conversations         | 4GB RAM         |
| `neural-chat` | 3.8GB | Optimized chat responses       | 6GB RAM         |
| `phi3`        | 2.2GB | Efficient empathetic responses | 4GB RAM         |

#### Lightweight Options

| Model     | Size  | Best For                     | Memory Required |
| --------- | ----- | ---------------------------- | --------------- |
| `mistral` | 4.1GB | Fast responses               | 6GB RAM         |
| `gemma`   | 1.7GB | Resource-constrained systems | 3GB RAM         |
| `qwen`    | 1.9GB | Multilingual support         | 3GB RAM         |

#### High-Quality Options

| Model       | Size  | Best For                       | Memory Required |
| ----------- | ----- | ------------------------------ | --------------- |
| `llama3.1`  | 4.7GB | Best quality responses         | 8GB RAM         |
| `vicuna`    | 4.2GB | Detailed conversations         | 6GB RAM         |
| `codellama` | 3.8GB | Technical mental health topics | 6GB RAM         |

### Text-to-Speech (TTS) Models

#### Currently Supported

- **gTTS** (Google Text-to-Speech) - Cloud-based, high quality
- **pyttsx3** - Local TTS, offline capability

#### Future Ollama TTS Models

- **xtts** - Experimental high-quality TTS
- **bark** - Advanced voice generation
- **tortoise-tts** - Premium quality synthesis

### Speech-to-Text (STT) Models

#### Whisper Models (via OpenAI)

| Model    | Size   | Accuracy  | Speed     | Memory |
| -------- | ------ | --------- | --------- | ------ |
| `tiny`   | 39MB   | Good      | Very Fast | 1GB    |
| `base`   | 74MB   | Better    | Fast      | 1GB    |
| `small`  | 244MB  | Good      | Medium    | 2GB    |
| `medium` | 769MB  | Very Good | Slow      | 5GB    |
| `large`  | 1550MB | Excellent | Very Slow | 10GB   |

#### Future Ollama STT Models

- **whisper** - Whisper via Ollama
- **wav2vec2** - Facebook's STT model

## Configuration

### Environment Variables

```bash
# === PRIMARY LLM CONFIGURATION ===
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2
OLLAMA_TIMEOUT=30

# Model Parameters
OLLAMA_TEMPERATURE=0.7        # Creativity (0.0-2.0)
OLLAMA_TOP_P=0.9             # Nucleus sampling
OLLAMA_TOP_K=40              # Top-k sampling
OLLAMA_MAX_TOKENS=200        # Maximum response length

# === TTS CONFIGURATION ===
USE_TTS=true
TTS_ENGINE=gtts              # Options: gtts, pyttsx3, ollama
TTS_SPEED=1.0
TTS_LANGUAGE=en
TTS_QUALITY=medium           # Options: low, medium, high

# === STT CONFIGURATION ===
USE_STT=true
STT_MODEL_SIZE=tiny          # Options: tiny, base, small, medium, large
STT_ENGINE=whisper           # Options: whisper, ollama

# === EXPERIMENTAL OLLAMA TTS/STT ===
OLLAMA_TTS_MODEL=xtts        # Future feature
OLLAMA_STT_MODEL=whisper     # Future feature
```

### Performance Tuning

```bash
# Memory Management
OLLAMA_MEMORY_LIMIT=4GB
OLLAMA_SWAP_SIZE=2GB
OLLAMA_NUM_THREAD=4          # CPU threads
OLLAMA_NUM_GPU=0             # GPU layers (0 = CPU only)

# Context Management
OLLAMA_CONTEXT_LENGTH=2048   # Context window
OLLAMA_NUM_CTX=2048         # Context size
OLLAMA_NUM_PREDICT=200      # Max tokens to generate
```

## Installation and Setup

### 1. Install Ollama

```bash
# Windows
# Download from https://ollama.ai/download

# macOS
brew install ollama

# Linux
curl -fsSL https://ollama.ai/install.sh | sh
```

### 2. Start Ollama Server

```bash
ollama serve
```

### 3. Install Recommended Models

```bash
# Quick setup for MindEase
python advanced_ollama_manager.py optimize

# Manual installation
ollama pull llama3.2
ollama pull mistral
ollama pull phi3
```

### 4. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment

```bash
cp .env.example .env
# Edit .env with your preferred models
```

### 6. Start MindEase

```bash
python startup.py
```

## Usage Examples

### Basic Text Chat with Ollama

```python
import asyncio
from ollama_ai_models import model_manager

async def chat_example():
    await model_manager.initialize_models()

    message = "I'm feeling anxious about my job interview tomorrow"
    response = await model_manager.generate_response(message)
    print(f"MindEase: {response}")

asyncio.run(chat_example())
```

### Voice Interaction

```python
# Speech-to-Text
audio_base64 = "..."  # Base64 encoded audio
text = await model_manager.speech_to_text(audio_base64)

# Generate response
response = await model_manager.generate_response(text)

# Text-to-Speech
audio_response = await model_manager.text_to_speech(response)
```

### Model Management

```python
# Check available models
status = model_manager.models_loaded()
print(status)  # {'ollama': True, 'stt': True, 'tts': True}

# Test model performance
from advanced_ollama_manager import AdvancedOllamaManager
manager = AdvancedOllamaManager()
results = await manager.test_model("llama3.2")
```

## Docker Deployment

### Using Docker Compose with Ollama

```bash
# Start full stack with Ollama
docker-compose -f docker-compose.ollama.yml up -d

# Check services
docker-compose -f docker-compose.ollama.yml ps

# View logs
docker-compose -f docker-compose.ollama.yml logs -f backend
```

### Services Included

1. **Ollama Service**: Local LLM hosting
2. **Backend Service**: MindEase API with Ollama integration
3. **Frontend Service**: React UI
4. **Model Downloader**: Automatic model installation

## API Endpoints

### Health Check with Model Status

```bash
GET /health
```

Response:

```json
{
  "status": "healthy",
  "version": "1.0.0",
  "models_loaded": {
    "ollama": true,
    "stt": true,
    "tts": true
  },
  "ai_type": "ollama",
  "timestamp": "2025-08-26T11:55:21.210Z"
}
```

### Chat with Voice Support

```bash
POST /api/v1/chat/text
Content-Type: application/json

{
  "message": "I need help with anxiety",
  "conversation_id": "optional-uuid",
  "voice_enabled": true
}
```

Response:

```json
{
  "response": "I understand you're dealing with anxiety...",
  "conversation_id": "uuid",
  "timestamp": "2025-08-26T11:55:21.210Z",
  "is_crisis_detected": false,
  "audio_url": "/api/v1/tts/audio-id",
  "model_used": "llama3.2"
}
```

## Performance Optimization

### Model Selection by Use Case

#### Low Resource Systems (< 4GB RAM)

```bash
OLLAMA_MODEL=gemma           # 1.7GB, efficient
# OR
OLLAMA_MODEL=qwen            # 1.9GB, good quality
```

#### Balanced Systems (4-8GB RAM)

```bash
OLLAMA_MODEL=llama3.2        # 2.0GB, best balance
# OR
OLLAMA_MODEL=phi3            # 2.2GB, Microsoft optimized
```

#### High-End Systems (> 8GB RAM)

```bash
OLLAMA_MODEL=llama3.1        # 4.7GB, highest quality
# OR
OLLAMA_MODEL=vicuna          # 4.2GB, detailed responses
```

### Speed vs Quality Trade-offs

#### Prioritize Speed

```bash
OLLAMA_MODEL=mistral
OLLAMA_TEMPERATURE=0.5
OLLAMA_MAX_TOKENS=100
STT_MODEL_SIZE=tiny
```

#### Prioritize Quality

```bash
OLLAMA_MODEL=llama3.1
OLLAMA_TEMPERATURE=0.8
OLLAMA_MAX_TOKENS=300
STT_MODEL_SIZE=medium
```

#### Balanced Configuration

```bash
OLLAMA_MODEL=llama3.2
OLLAMA_TEMPERATURE=0.7
OLLAMA_MAX_TOKENS=200
STT_MODEL_SIZE=small
```

## Troubleshooting

### Common Issues

#### Ollama Not Responding

```bash
# Check Ollama status
curl http://localhost:11434/api/tags

# Restart Ollama
ollama serve

# Check logs
docker logs mindease-ollama
```

#### Model Not Found

```bash
# List available models
ollama list

# Pull missing model
ollama pull llama3.2

# Use model manager
python advanced_ollama_manager.py status
```

#### Memory Issues

```bash
# Use smaller model
OLLAMA_MODEL=gemma

# Reduce context
OLLAMA_CONTEXT_LENGTH=1024

# Limit tokens
OLLAMA_MAX_TOKENS=100
```

#### Slow Responses

```bash
# Use faster model
OLLAMA_MODEL=mistral

# Reduce temperature
OLLAMA_TEMPERATURE=0.5

# Use CPU threads
OLLAMA_NUM_THREAD=8
```

### Performance Monitoring

```bash
# Check system resources
docker stats mindease-ollama mindease-backend

# Monitor response times
python advanced_ollama_manager.py test llama3.2

# Health check
curl http://localhost:8000/health
```

## Future Enhancements

### Planned Features

1. **Native Ollama TTS/STT**: Direct integration without external dependencies
2. **Multimodal Support**: Vision and audio processing
3. **Custom Model Training**: Fine-tuning for mental health conversations
4. **Edge Deployment**: ARM and mobile device support
5. **Real-time Streaming**: Streaming responses and audio

### Experimental Features

1. **Voice Cloning**: Personalized TTS voices
2. **Emotion Detection**: Audio-based emotion analysis
3. **Multilingual Support**: Non-English conversation support
4. **Custom Personalities**: Different AI personalities for different therapy approaches

## Support and Resources

### Documentation

- [Ollama Documentation](https://ollama.ai/docs)
- [Whisper Documentation](https://github.com/openai/whisper)
- [MindEase GitHub](https://github.com/mindease/mindease)

### Community

- [Ollama Discord](https://discord.gg/ollama)
- [MindEase Issues](https://github.com/mindease/mindease/issues)

### Model Sources

- [Ollama Model Library](https://ollama.ai/library)
- [Hugging Face Models](https://huggingface.co/models)

---

For additional support or questions about the Ollama TTS/STT integration, please check the GitHub issues or contact the development team.
