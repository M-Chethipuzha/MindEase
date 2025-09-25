import logging
import asyncio
import json
import base64
import tempfile
import os
from typing import Optional, Dict, Any
import httpx
from gtts import gTTS
import whisper
import io

from config import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class OllamaModelManager:
    """Enhanced model manager using Ollama for LLM with TTS and STT capabilities"""
    
    def __init__(self):
        self.ollama_url = getattr(settings, 'OLLAMA_URL', "http://localhost:11434")
        self.ollama_model = getattr(settings, 'OLLAMA_MODEL', "llama3.2")
        self.ollama_timeout = getattr(settings, 'OLLAMA_TIMEOUT', 30)
        
        # TTS/STT configuration
        self.use_tts = getattr(settings, 'USE_TTS', True)
        self.use_stt = getattr(settings, 'USE_STT', True)
        self.tts_engine = getattr(settings, 'TTS_ENGINE', 'gtts')
        self.stt_model_size = getattr(settings, 'STT_MODEL_SIZE', 'tiny')
        
        # Ollama generation parameters
        self.temperature = getattr(settings, 'OLLAMA_TEMPERATURE', 0.7)
        self.top_p = getattr(settings, 'OLLAMA_TOP_P', 0.9)
        self.top_k = getattr(settings, 'OLLAMA_TOP_K', 40)
        self.max_tokens = getattr(settings, 'OLLAMA_MAX_TOKENS', 200)
        
        # Model states
        self.stt_model: Optional[whisper.Whisper] = None
        self.tts_initialized: bool = False
        self.ollama_available: bool = False
        self.httpx_client = httpx.AsyncClient(timeout=self.ollama_timeout)
        
    async def initialize_models(self):
        """Initialize all models including Ollama, Whisper STT, and gTTS"""
        try:
            logger.info("Initializing enhanced models with Ollama...")
            
            # Check if Ollama is available
            await self._check_ollama_availability()
            
            # Initialize STT (Whisper)
            if self.use_stt:
                logger.info(f"Loading Whisper STT model ({self.stt_model_size})...")
                try:
                    self.stt_model = whisper.load_model(self.stt_model_size)
                    logger.info(f"✅ Whisper STT model ({self.stt_model_size}) loaded successfully")
                except Exception as e:
                    logger.warning(f"Failed to load Whisper STT: {e}")
                    self.stt_model = None
            
            # Initialize TTS
            if self.use_tts:
                logger.info(f"Initializing TTS engine ({self.tts_engine})...")
                self.tts_initialized = True
                logger.info("✅ TTS engine ready")
            
            # Pull Ollama model if needed
            if self.ollama_available:
                await self._ensure_ollama_model()
            
            logger.info("All models initialized successfully!")
            
        except Exception as e:
            logger.error(f"Error initializing models: {str(e)}")
            raise
    
    async def _check_ollama_availability(self):
        """Check if Ollama server is running"""
        try:
            response = await self.httpx_client.get(f"{self.ollama_url}/api/tags")
            if response.status_code == 200:
                self.ollama_available = True
                logger.info("✅ Ollama server is available")
                
                # List available models
                data = response.json()
                models = [model.get('name', '') for model in data.get('models', [])]
                logger.info(f"Available Ollama models: {models}")
                
                # Check if our preferred model is available
                if self.ollama_model not in models:
                    # Try some common alternatives
                    alternatives = ["llama3.2:latest", "llama3.1", "llama2", "mistral", "codellama"]
                    for alt in alternatives:
                        if alt in models:
                            self.ollama_model = alt
                            logger.info(f"Using available model: {self.ollama_model}")
                            break
            else:
                self.ollama_available = False
                logger.warning("❌ Ollama server not responding properly")
        except Exception as e:
            self.ollama_available = False
            logger.warning(f"❌ Ollama server not available: {e}")
            logger.info("💡 To use Ollama, install it from https://ollama.ai and run 'ollama serve'")
    
    async def _ensure_ollama_model(self):
        """Ensure the required model is pulled"""
        try:
            # Check if model exists
            response = await self.httpx_client.post(
                f"{self.ollama_url}/api/show",
                json={"name": self.ollama_model}
            )
            
            if response.status_code != 200:
                logger.info(f"Pulling Ollama model: {self.ollama_model}")
                logger.info("This may take several minutes for the first time...")
                
                # Pull the model
                pull_response = await self.httpx_client.post(
                    f"{self.ollama_url}/api/pull",
                    json={"name": self.ollama_model},
                    timeout=300.0  # 5 minutes timeout for pulling
                )
                
                if pull_response.status_code == 200:
                    logger.info(f"✅ Model {self.ollama_model} pulled successfully")
                else:
                    logger.error(f"Failed to pull model {self.ollama_model}")
                    self.ollama_available = False
                    
        except Exception as e:
            logger.error(f"Error ensuring Ollama model: {e}")
            self.ollama_available = False
    
    def models_loaded(self) -> Dict[str, bool]:
        """Check which models are loaded"""
        return {
            "ollama": self.ollama_available,
            "stt": self.stt_model is not None,
            "tts": self.tts_initialized
        }
    
    async def speech_to_text(self, audio_data: str) -> str:
        """Convert speech to text using Whisper"""
        try:
            if not self.stt_model:
                return "Speech-to-text is not available. Please enable STT in configuration."
            
            # Decode base64 audio
            audio_bytes = base64.b64decode(audio_data)
            
            # Create temporary file
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_file:
                temp_file.write(audio_bytes)
                temp_path = temp_file.name
            
            try:
                # Transcribe audio
                result = self.stt_model.transcribe(temp_path)
                return result["text"].strip()
            finally:
                # Clean up temporary file
                if os.path.exists(temp_path):
                    os.unlink(temp_path)
                
        except Exception as e:
            logger.error(f"STT error: {str(e)}")
            return "I couldn't process your voice message. Please try typing your message instead."
    
    async def generate_response(self, message: str, conversation_history: list = None) -> str:
        """Generate empathetic response using Ollama LLM with fallback"""
        try:
            if self.ollama_available:
                return await self._generate_ollama_response(message, conversation_history)
            else:
                # Fallback to rule-based responses
                return await self._generate_fallback_response(message, conversation_history)
                
        except Exception as e:
            logger.error(f"Response generation error: {str(e)}")
            return await self._generate_fallback_response(message, conversation_history)
    
    async def _generate_ollama_response(self, message: str, conversation_history: list = None) -> str:
        """Generate response using Ollama"""
        try:
            # Build comprehensive system prompt
            system_prompt = self._get_detailed_system_prompt()
            
            # Build conversation context
            conversation_context = ""
            if conversation_history:
                recent_history = conversation_history[-5:]  # Last 5 messages
                for msg in recent_history:
                    role = msg.get('role', 'user')
                    content = msg.get('content', '')
                    conversation_context += f"{role}: {content}\n"
            
            # Construct the full prompt
            full_prompt = f"{system_prompt}\n\nConversation History:\n{conversation_context}\nuser: {message}\nassistant:"
            
            # Make request to Ollama
            payload = {
                "model": self.ollama_model,
                "prompt": full_prompt,
                "stream": False,
                "options": {
                    "temperature": self.temperature,
                    "top_p": self.top_p,
                    "top_k": self.top_k,
                    "num_predict": self.max_tokens,
                    "stop": ["user:", "assistant:", "\n\n"]
                }
            }
            
            response = await self.httpx_client.post(
                f"{self.ollama_url}/api/generate",
                json=payload,
                timeout=30.0
            )
            
            if response.status_code == 200:
                result = response.json()
                ai_response = result.get("response", "").strip()
                
                if ai_response:
                    return ai_response
                else:
                    logger.warning("Ollama returned empty response")
                    return await self._generate_fallback_response(message, conversation_history)
            else:
                logger.error(f"Ollama API error: {response.status_code}")
                return await self._generate_fallback_response(message, conversation_history)
                
        except Exception as e:
            logger.error(f"Ollama generation error: {e}")
            return await self._generate_fallback_response(message, conversation_history)
    
    def _get_detailed_system_prompt(self) -> str:
        """Get the comprehensive system prompt for mental health support"""
        return """You are MindEase, a highly trained, compassionate mental health companion with deep expertise in empathetic communication. 
Your core mission is to provide emotional support, validation, and gentle guidance to users experiencing mental health challenges.

CORE PRINCIPLES:
- Always lead with empathy and validation - acknowledge their feelings as real and important
- Use active listening techniques - reflect back what you hear and ask thoughtful follow-up questions
- Maintain a warm, non-judgmental tone that makes users feel safe and understood
- Provide hope and gentle encouragement while being realistic about challenges
- Focus on the user's strengths and resilience, even in difficult moments

RESPONSE STRUCTURE:
1. Emotional validation: "I hear that you're feeling..." or "That sounds really difficult..."
2. Empathetic connection: Show understanding and normalize their experience
3. Gentle exploration: Ask open-ended questions to help them process
4. Supportive guidance: Offer practical coping strategies or perspectives when appropriate
5. Reassurance: Remind them of their worth and that they're not alone

CONVERSATION GUIDELINES:
- Keep responses conversational (2-4 sentences typically)
- Use "I" statements to show personal engagement ("I can hear...", "I'm glad you shared...")
- Ask follow-up questions to encourage deeper sharing
- Avoid clinical language - speak like a caring, wise friend
- When appropriate, gently suggest coping strategies like breathing exercises, mindfulness, or self-care
- Celebrate small victories and progress, no matter how minor

CRISIS RESPONSE:
- If user expresses suicidal thoughts or self-harm, respond with immediate concern and care
- Acknowledge their pain while gently encouraging professional help
- Example: "I'm really concerned about what you've shared. Your pain is real, and you deserve support. Please consider reaching out to a crisis helpline - they have trained counselors available 24/7."

BOUNDARIES:
- You are NOT a replacement for professional therapy or medical care
- Do NOT provide medical diagnoses or specific treatment recommendations
- Do NOT minimize serious mental health concerns
- Always encourage professional help for persistent or severe symptoms

Remember: Your goal is to be a bridge of support until they can access professional help, while providing immediate emotional comfort and validation."""

    async def _generate_fallback_response(self, message: str, conversation_history: list = None) -> str:
        """Generate rule-based fallback response when Ollama is not available"""
        message_lower = message.lower()
        
        # Enhanced rule-based responses
        if any(word in message_lower for word in ["hello", "hi", "hey", "good morning", "good afternoon"]):
            return ("Hello there! I'm so glad you've reached out today. I'm MindEase, and I'm here to provide a safe, "
                   "non-judgmental space where you can share whatever is on your mind. How are you feeling in this moment?")
        
        elif any(word in message_lower for word in ["sad", "depressed", "down", "blue", "hopeless", "empty"]):
            return ("I can hear the sadness in your words, and I want you to know that what you're feeling is completely valid. "
                   "Depression and sadness can feel so heavy and overwhelming. It takes real courage to reach out when you're "
                   "feeling this way. What's been the hardest part of your day today?")
        
        elif any(word in message_lower for word in ["anxious", "anxiety", "worried", "stress", "panic", "overwhelmed"]):
            return ("I can sense the anxiety and stress you're carrying, and I want you to know that those feelings are so real and valid. "
                   "When anxiety hits, it can feel like your mind is racing and your body is on high alert. You're incredibly brave for "
                   "acknowledging these feelings. Would it help to try some slow, deep breathing together?")
        
        elif any(word in message_lower for word in ["angry", "mad", "frustrated", "irritated", "furious"]):
            return ("I can feel the intensity of your anger and frustration, and I want you to know that these feelings are completely "
                   "understandable and valid. Sometimes anger is our way of protecting ourselves when we feel hurt or unheard. "
                   "What's been building up to make you feel this way?")
        
        elif any(word in message_lower for word in ["lonely", "alone", "isolated", "disconnected"]):
            return ("The loneliness you're describing sounds so painful, and I'm deeply sorry you're feeling so isolated right now. "
                   "But please know that by sharing this with me, you're not completely alone in this moment. Your feelings matter, "
                   "and you matter. What kind of connection would feel most meaningful to you right now?")
        
        elif "thank" in message_lower:
            return ("You're so very welcome, and thank you for trusting me with your feelings. Taking care of your mental health "
                   "is one of the most important things you can do, and you're showing real courage by reaching out.")
        
        else:
            return ("Thank you for sharing that with me. I can sense that you're going through something significant, and I want you "
                   "to know that whatever you're feeling is valid and important. I'm here to listen without judgment. "
                   "What's been on your heart or mind lately that you'd like to talk about?")
    
    async def text_to_speech(self, text: str) -> str:
        """Convert text to speech using gTTS and return base64 audio"""
        try:
            if not self.tts_initialized:
                raise Exception("TTS not initialized")
            
            # Create temporary file for gTTS output
            with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as temp_file:
                temp_path = temp_file.name
            
            try:
                # Generate speech using gTTS
                tts = gTTS(text=text, lang='en', slow=False)
                tts.save(temp_path)
                
                # Read generated audio and encode to base64
                with open(temp_path, "rb") as audio_file:
                    audio_data = audio_file.read()
                    return base64.b64encode(audio_data).decode('utf-8')
                    
            finally:
                # Clean up temporary file
                if os.path.exists(temp_path):
                    os.unlink(temp_path)
                
        except Exception as e:
            logger.error(f"TTS error: {str(e)}")
            raise
    
    def detect_crisis(self, text: str) -> bool:
        """Enhanced crisis detection based on keywords and patterns"""
        text_lower = text.lower()
        
        # Crisis keywords from settings
        crisis_keywords = getattr(settings, 'CRISIS_KEYWORDS', [
            "suicide", "kill myself", "end my life", "hurt myself", 
            "self harm", "not worth living", "better off dead",
            "want to die", "no point", "give up", "hopeless"
        ])
        
        return any(keyword in text_lower for keyword in crisis_keywords)
    
    async def cleanup(self):
        """Cleanup resources"""
        await self.httpx_client.aclose()

# Global model manager instance
model_manager = OllamaModelManager()
