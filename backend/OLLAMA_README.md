# MindEase Backend with Ollama Integration

## Overview

MindEase now supports multiple AI backends with intelligent fallback:

1. **Ollama** (Primary) - Local LLM with privacy and customization
2. **Hugging Face** (Secondary) - Cloud-based models
3. **Simple AI** (Fallback) - Rule-based responses

## Architecture

### AI Model Priority System

The backend automatically selects the best available AI system:

```
Ollama Models (ollama_ai_models.py)
    ↓ (if not available)
Hugging Face Models (ai_models.py)
    ↓ (if not available)
Simple Rule-based Models (simple_ai_models.py)
```

### Ollama Integration Features

- **Local LLM Processing**: Privacy-first with local model execution
- **Speech-to-Text**: Whisper integration for voice input
- **Text-to-Speech**: gTTS for voice responses
- **Context Awareness**: Maintains conversation history
- **Crisis Detection**: Identifies mental health emergencies
- **Empathetic Responses**: Specialized mental health prompting

## Setup Instructions

### 1. Install Ollama

#### Windows

```bash
# Download from https://ollama.ai/download
# Run the installer
# Start Ollama
ollama serve
```

#### macOS

```bash
# Download from https://ollama.ai/download
# Install the .dmg file
# Ollama starts automatically
```

#### Linux

```bash
curl -fsSL https://ollama.ai/install.sh | sh
ollama serve
```

### 2. Install Python Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 3. Setup and Configure Models

```bash
# Run the interactive setup
python setup_ollama.py

# Or manually install a model
ollama pull llama3.2
```

### 4. Start the Backend

```bash
python main.py
```

## Configuration

### Environment Variables

```bash
# .env file
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2
USE_STT=true
USE_TTS=true
```

### Model Selection

Edit `ollama_ai_models.py` to change the default model:

```python
self.ollama_model = "llama3.2"  # Change to your preferred model
```

## API Endpoints

### Health Check

```bash
GET /health
```

Returns AI backend status and loaded models:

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
  "timestamp": "2025-01-01T12:00:00"
}
```

### Text Chat

```bash
POST /api/v1/chat/text
```

Request:

```json
{
  "message": "I'm feeling anxious about work",
  "conversation_id": "optional-uuid"
}
```

Response:

```json
{
  "response": "I can hear the anxiety in your words about work, and that's completely understandable...",
  "conversation_id": "uuid",
  "timestamp": "2025-01-01T12:00:00",
  "is_crisis_detected": false,
  "audio_url": "/api/v1/tts/audio-id"
}
```

### Voice Chat

```bash
POST /api/v1/chat/audio
```

Request:

```json
{
  "audio_data": "base64-encoded-audio",
  "format": "wav"
}
```

## Recommended Models

### For Mental Health Conversations

1. **llama3.2** (Recommended)

   - Best balance of empathy and performance
   - Good at understanding emotional context
   - Size: ~2GB

2. **llama3.1**

   - Excellent conversational abilities
   - Strong emotional intelligence
   - Size: ~4.7GB

3. **mistral**
   - Fast and lightweight
   - Good for quick responses
   - Size: ~4.1GB

### Model Comparison

| Model    | Size  | Speed  | Empathy   | Memory    |
| -------- | ----- | ------ | --------- | --------- |
| llama3.2 | 2GB   | Fast   | Excellent | Good      |
| llama3.1 | 4.7GB | Medium | Excellent | Excellent |
| mistral  | 4.1GB | Fast   | Good      | Good      |

## Development

### Adding New Models

1. Install the model with Ollama:

```bash
ollama pull model-name
```

2. Update the model list in `ollama_ai_models.py`:

```python
self.ollama_model = "model-name"
```

### Customizing Prompts

Edit the `_get_detailed_system_prompt()` method in `ollama_ai_models.py` to customize the AI personality and responses.

### Testing

```bash
# Check Ollama status
python setup_ollama.py check

# List available models
python setup_ollama.py models

# Test the health endpoint
curl http://localhost:8000/health
```

## Troubleshooting

### Common Issues

#### Ollama Not Starting

```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Start Ollama
ollama serve
```

#### Model Not Found

```bash
# List installed models
ollama list

# Pull missing model
ollama pull llama3.2
```

#### Memory Issues

- Use smaller models like `llama3.2` instead of larger ones
- Adjust Ollama memory settings
- Monitor system resources

#### Slow Responses

- Use faster models like `mistral`
- Reduce max_tokens in the generation settings
- Consider using GPU acceleration

### Performance Optimization

#### Hardware Requirements

- **Minimum**: 8GB RAM, CPU-only
- **Recommended**: 16GB RAM, dedicated GPU
- **Optimal**: 32GB RAM, modern GPU

#### Model Performance Tips

1. Use quantized models for faster inference
2. Adjust temperature and top_p for response quality
3. Limit conversation history for memory efficiency
4. Consider model-specific optimizations

## Security Considerations

### Privacy Benefits

- All processing happens locally
- No data sent to external services
- Complete control over conversations
- HIPAA-friendly architecture

### Security Best Practices

1. Keep Ollama updated
2. Use secure network configurations
3. Implement proper access controls
4. Monitor resource usage
5. Regular security audits

## Integration Testing

### Quick Test Script

```python
import asyncio
import httpx

async def test_mindease():
    async with httpx.AsyncClient() as client:
        # Test health
        health = await client.get("http://localhost:8000/health")
        print("Health:", health.json())

        # Test chat
        chat = await client.post(
            "http://localhost:8000/api/v1/chat/text",
            json={"message": "Hello, I'm feeling anxious"}
        )
        print("Chat:", chat.json())

asyncio.run(test_mindease())
```

## Contributing

When contributing to the Ollama integration:

1. Test with multiple models
2. Ensure fallback systems work
3. Maintain privacy standards
4. Document model-specific behaviors
5. Update setup scripts for new features

## Support

For issues with:

- **Ollama**: Visit https://ollama.ai/docs
- **MindEase Backend**: Check GitHub issues
- **Model Performance**: See model-specific documentation
- **Setup Problems**: Run `python setup_ollama.py check`
