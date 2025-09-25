# 🚀 MindEase - Quick Start Guide

## 🏃‍♂️ Quick Setup (5 minutes)

### Option 1: Automated Setup (Recommended)

**Windows:**

```bash
# Run the setup script
setup.bat
```

**macOS/Linux:**

```bash
# Make script executable and run
chmod +x setup.sh
./setup.sh
```

### Option 2: Manual Setup

1. **Install Dependencies:**

   - Python 3.9+ ([Download](https://python.org))
   - Node.js 16+ ([Download](https://nodejs.org))

2. **Backend Setup:**

   ```bash
   cd backend
   python -m venv venv

   # Windows:
   venv\Scripts\activate
   # macOS/Linux:
   source venv/bin/activate

   pip install -r requirements.txt
   copy .env.example .env  # Windows
   cp .env.example .env    # macOS/Linux
   ```

3. **Frontend Setup:**
   ```bash
   cd frontend
   npm install
   ```

### Option 3: Docker (One Command)

```bash
docker-compose up --build
```

## 🎯 Running the Application

### Local Development

**Terminal 1 (Backend):**

```bash
cd backend
venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux
python main.py
```

**Terminal 2 (Frontend):**

```bash
cd frontend
npm start
```

**Open Browser:** http://localhost:3000

### Docker

```bash
docker-compose up
```

**Open Browser:** http://localhost:3000

## 🧪 Testing the Gradio Demo

For a quick web-based demo:

```bash
pip install -r requirements-gradio.txt
python gradio_app.py
```

## 🔧 Quick Configuration

Edit `backend/.env`:

```bash
# Use GPU if available
DEVICE=cuda  # or cpu

# Model options (lighter = faster)
LLM_MODEL=microsoft/DialoGPT-medium
STT_MODEL=openai/whisper-tiny
```

## 🎨 Features to Try

1. **Text Chat**: Type messages for empathetic responses
2. **Voice Chat**: Hold microphone button to speak
3. **Dark Mode**: Toggle theme in top-right
4. **Crisis Detection**: Try typing about stress/anxiety (will show resources)

## 🆘 Troubleshooting

**"Models not loading":**

- Ensure internet connection for first-time model download
- Models are cached after first download (~2GB total)

**"Port already in use":**

- Backend: Change port in `main.py` (default: 8000)
- Frontend: Change port with `npm start -- --port 3001`

**"Permission denied on microphone":**

- Allow microphone access in browser settings
- Use HTTPS in production for voice features

## 📚 Next Steps

- Read full [README.md](README.md) for detailed documentation
- Check [API docs](http://localhost:8000/docs) when backend is running
- Explore model configurations in `backend/config.py`
- Customize the UI in `frontend/src/components/`

## 🤝 Support

- 📖 Full docs: README.md
- 🐛 Issues: GitHub Issues
- 💬 Questions: Check the code comments

---

**Happy chatting with MindEase! 🧠💙**
