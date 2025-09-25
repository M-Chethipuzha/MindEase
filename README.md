# 🧠 MindEase - AI-Powered Mental Health Support Chatbot

MindEase is a compassionate AI companion designed to provide empathetic, conversational support for users facing stress, anxiety, or loneliness. Built with Hugging Face open-source models for lightweight, efficient, and cost-effective deployment.

## ⚠️ Important Disclaimer

MindEase provides emotional support but is **not a replacement for professional therapy**. In crisis situations, please contact emergency services or a crisis hotline immediately.

## 🚀 Features

- **💬 Text & Voice Chat**: Seamless conversation with Speech-to-Text and Text-to-Speech
- **🤖 Empathetic AI**: Powered by Microsoft DialoGPT with custom prompt engineering
- **🎙️ Voice Recognition**: OpenAI Whisper for accurate speech transcription
- **🔊 Natural Speech**: High-quality text-to-speech synthesis
- **🌓 Dark/Light Theme**: Comfortable viewing in any lighting
- **📱 Responsive Design**: Works on desktop, tablet, and mobile
- **🆘 Crisis Detection**: Automatic detection of crisis keywords with resource provision
- **🔒 Privacy-Focused**: On-device inference possible, no personal data storage

## 🛠️ Tech Stack

### Backend

- **FastAPI**: Modern, fast web framework
- **Hugging Face Transformers**: LLM and AI model integration
- **OpenAI Whisper**: Speech-to-text processing
- **TTS (Text-to-Speech)**: Voice synthesis
- **Python 3.9+**: Core runtime

### Frontend

- **React 18**: Modern UI framework
- **React Icons**: Beautiful iconography
- **Responsive CSS**: Mobile-first design
- **Web Audio API**: Voice recording capabilities

### AI Models

- **LLM**: Microsoft DialoGPT-medium (conversational AI)
- **STT**: OpenAI Whisper-tiny (speech recognition)
- **TTS**: ESPnet LJSpeech VITS (speech synthesis)

## 📋 Prerequisites

- **Python 3.9+**
- **Node.js 16+**
- **Git**
- **Docker & Docker Compose** (for containerized deployment)

## 🔧 Installation

### Option 1: Local Development Setup

#### 1. Clone the Repository

```bash
git clone <repository-url>
cd MindEase
```

#### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
copy .env.example .env  # Windows
cp .env.example .env    # macOS/Linux

# Edit .env file with your configurations
```

#### 3. Frontend Setup

```bash
cd ../frontend

# Install dependencies
npm install

# Create environment file (optional)
echo "REACT_APP_API_URL=http://localhost:8000" > .env
```

#### 4. Run the Application

```bash
# Terminal 1 - Start Backend
cd backend
python main.py

# Terminal 2 - Start Frontend
cd frontend
npm start
```

### Option 2: Docker Deployment

#### 1. Clone and Setup

```bash
git clone <repository-url>
cd MindEase

# Copy environment file
copy backend\.env.example backend\.env  # Windows
cp backend/.env.example backend/.env    # macOS/Linux
```

#### 2. Run with Docker Compose

```bash
docker-compose up --build
```

## 🌐 Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## 📖 Usage

### Text Chat

1. Type your message in the text input
2. Press Enter or click the send button
3. MindEase will respond with empathetic support

### Voice Chat

1. Hold down the microphone button
2. Speak your message
3. Release the button to send
4. Receive both text and audio responses

### Features

- **Crisis Detection**: Automatic recognition of crisis language with resource links
- **Conversation Memory**: Context-aware responses within sessions
- **Theme Toggle**: Switch between light and dark modes
- **Responsive Design**: Works on all device sizes

## 🔧 Configuration

### Backend Configuration (.env)

```bash
# Model Configuration
LLM_MODEL=microsoft/DialoGPT-medium
STT_MODEL=openai/whisper-tiny
TTS_MODEL=espnet/kan-bayashi_ljspeech_vits

# Device (cpu or cuda for GPU acceleration)
DEVICE=cpu

# Security
SECRET_KEY=your-secret-key-here
```

### Model Options

#### LLM Models (Conversational AI)

- `microsoft/DialoGPT-medium` (default)
- `microsoft/DialoGPT-large` (better quality, more resources)
- `facebook/blenderbot-400M-distill` (lightweight)
- `tiiuae/falcon-7b-instruct` (advanced, requires more GPU memory)

#### STT Models (Speech Recognition)

- `openai/whisper-tiny` (default, fast)
- `openai/whisper-small` (better accuracy)
- `openai/whisper-medium` (high accuracy, more resources)

#### TTS Models (Text-to-Speech)

- `espnet/kan-bayashi_ljspeech_vits` (default)
- `coqui/XTTS-v2` (multilingual, emotional tones)

## 📊 API Endpoints

### Health Check

- `GET /health` - Application health status

### Chat Endpoints

- `POST /api/v1/chat/text` - Text-based chat
- `POST /api/v1/chat/voice` - Voice-based chat

### Conversation Management

- `GET /api/v1/conversation/{id}` - Get conversation history
- `DELETE /api/v1/conversation/{id}` - Delete conversation
- `GET /api/v1/conversations` - List all conversations

## 🚀 Deployment

### Production Considerations

1. **Environment Variables**: Update `.env` with secure values
2. **HTTPS**: Enable SSL/TLS in production
3. **Database**: Replace in-memory storage with persistent database
4. **Monitoring**: Add logging and monitoring solutions
5. **Scaling**: Use load balancers for high traffic

### Cloud Deployment Options

- **Hugging Face Spaces**: Deploy as a Gradio/Streamlit app
- **Railway**: Simple deployment with database integration
- **AWS/GCP/Azure**: Full cloud infrastructure
- **DigitalOcean**: VPS deployment with Docker

## 🔒 Privacy & Security

- **No Personal Data Storage**: Conversations are not persistently stored by default
- **On-Device Processing**: Models can run locally without internet
- **Secure Communication**: HTTPS in production
- **Crisis Detection**: Automatic detection with appropriate resource links

## 🛠️ Development

### Adding New Features

1. **Backend**: Add endpoints in `main.py`, models in `models.py`
2. **Frontend**: Create components in `src/components/`
3. **AI Models**: Modify `ai_models.py` for new model integrations

### Testing

```bash
# Backend tests
cd backend
python -m pytest

# Frontend tests
cd frontend
npm test
```

## 📝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Crisis Resources

If you or someone you know is in crisis:

**United States:**

- 🔐 National Suicide Prevention Lifeline: **988**
- 💬 Crisis Text Line: Text **HOME** to **741741**
- 🌐 Website: https://suicidepreventionlifeline.org

**International:**

- 🌍 Find local crisis resources: https://findahelpline.com

## 🙏 Acknowledgments

- Hugging Face for providing open-source AI models
- OpenAI for Whisper speech recognition
- The mental health community for guidance on empathetic AI design
- All contributors and users who help improve MindEase

## 📞 Support

For technical support or questions:

- Create an issue on GitHub
- Check the documentation at `/docs`
- Review the API documentation at `/docs` (when running)

---

**Remember: MindEase is a supportive tool, but professional help should always be sought for serious mental health concerns.**
