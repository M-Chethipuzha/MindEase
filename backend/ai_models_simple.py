import logging
from typing import Optional
import base64
import tempfile
import os
import random

try:
    from gtts import gTTS
    GTTS_AVAILABLE = True
except ImportError:
    GTTS_AVAILABLE = False

try:
    import torch
    import whisper
    from transformers import AutoTokenizer, AutoModelForCausalLM
    FULL_AI_AVAILABLE = True
except ImportError:
    FULL_AI_AVAILABLE = False

from config import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ModelManager:
    def __init__(self):
        self.stt_model: Optional = None
        self.llm_tokenizer: Optional = None
        self.llm_model: Optional = None
        self.tts_initialized: bool = GTTS_AVAILABLE
        self.device = settings.DEVICE
        self.ai_available = FULL_AI_AVAILABLE
        
    async def initialize_models(self):
        """Initialize all models"""
        try:
            logger.info("Initializing models...")
            
            if FULL_AI_AVAILABLE:
                # Initialize STT (Whisper)
                logger.info(f"Loading STT model: {settings.STT_MODEL}")
                self.stt_model = whisper.load_model("tiny")
                
                # Initialize LLM (DialoGPT)
                logger.info(f"Loading LLM model: {settings.LLM_MODEL}")
                self.llm_tokenizer = AutoTokenizer.from_pretrained(settings.LLM_MODEL)
                self.llm_model = AutoModelForCausalLM.from_pretrained(settings.LLM_MODEL)
                
                # Add padding token if not present
                if self.llm_tokenizer.pad_token is None:
                    self.llm_tokenizer.pad_token = self.llm_tokenizer.eos_token
            else:
                logger.warning("Full AI models not available, using fallback responses")
            
            # Initialize TTS (gTTS is ready to use)
            if GTTS_AVAILABLE:
                logger.info("TTS (gTTS) ready...")
                self.tts_initialized = True
            else:
                logger.warning("gTTS not available, audio responses disabled")
            
            logger.info("Model initialization completed!")
            
        except Exception as e:
            logger.error(f"Error initializing models: {str(e)}")
            # Don't raise, use fallback mode
            self.ai_available = False
    
    def models_loaded(self) -> dict:
        """Check which models are loaded"""
        return {
            "stt": self.stt_model is not None,
            "llm": self.llm_model is not None,
            "tts": self.tts_initialized,
            "fallback_mode": not self.ai_available
        }
    
    async def speech_to_text(self, audio_data: str) -> str:
        """Convert speech to text using Whisper or fallback"""
        try:
            if self.stt_model and FULL_AI_AVAILABLE:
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
                    os.unlink(temp_path)
            else:
                # Fallback: return placeholder text
                return "I heard your message, but speech recognition is currently unavailable."
                
        except Exception as e:
            logger.error(f"STT error: {str(e)}")
            return "Sorry, I couldn't process your audio message."
    
    async def generate_response(self, message: str, conversation_history: list = None) -> str:
        """Generate empathetic response using LLM or fallback"""
        try:
            if self.llm_model and self.llm_tokenizer and FULL_AI_AVAILABLE:
                # Use actual AI model
                system_prompt = (
                    "You are MindEase, a compassionate mental health companion. "
                    "Always respond with empathy, active listening, and gentle support. "
                    "Keep responses short and conversational. Avoid medical diagnosis. "
                    "If someone expresses crisis thoughts, gently suggest contacting a helpline. "
                    "Focus on validation and practical coping strategies."
                )
                
                # Build conversation context
                if conversation_history:
                    context = "\n".join([f"{msg['role']}: {msg['content']}" for msg in conversation_history[-5:]])
                    full_prompt = f"{system_prompt}\n\nConversation:\n{context}\nuser: {message}\nassistant:"
                else:
                    full_prompt = f"{system_prompt}\n\nuser: {message}\nassistant:"
                
                # Tokenize and generate
                inputs = self.llm_tokenizer.encode(full_prompt, return_tensors="pt")
                
                with torch.no_grad():
                    outputs = self.llm_model.generate(
                        inputs,
                        max_length=inputs.shape[1] + 100,
                        num_return_sequences=1,
                        temperature=0.7,
                        do_sample=True,
                        pad_token_id=self.llm_tokenizer.eos_token_id,
                        eos_token_id=self.llm_tokenizer.eos_token_id,
                        attention_mask=torch.ones_like(inputs)
                    )
                
                # Decode response
                response = self.llm_tokenizer.decode(outputs[0][inputs.shape[1]:], skip_special_tokens=True)
                
                # Clean up response
                response = response.strip()
                if not response:
                    response = "I hear you. Can you tell me more about how you're feeling?"
                
                return response
            else:
                # Use fallback empathetic responses
                return self._get_fallback_response(message)
            
        except Exception as e:
            logger.error(f"LLM error: {str(e)}")
            return self._get_fallback_response(message)
    
    def _get_fallback_response(self, message: str) -> str:
        """Provide empathetic fallback responses"""
        message_lower = message.lower()
        
        # Crisis detection
        crisis_keywords = ["suicide", "kill myself", "end my life", "hurt myself", "self harm"]
        if any(keyword in message_lower for keyword in crisis_keywords):
            return (
                "I'm really concerned about what you've shared. Your life has value, and there are people "
                "who want to help. Please consider reaching out to a crisis hotline - they have trained "
                "counselors available 24/7. In the US, you can call 988 or text HOME to 741741."
            )
        
        # Emotional state responses
        if any(word in message_lower for word in ["sad", "depressed", "down", "upset"]):
            responses = [
                "I'm sorry you're feeling this way. It's okay to feel sad sometimes. Would you like to talk about what's making you feel down?",
                "Thank you for sharing that with me. Feeling sad is a normal human emotion. What's been weighing on your mind?",
                "I hear that you're going through a difficult time. You're not alone in feeling this way. Can you tell me more about what's happening?"
            ]
        elif any(word in message_lower for word in ["anxious", "worried", "stressed", "panic"]):
            responses = [
                "Anxiety can feel overwhelming. You're brave for reaching out. Would you like to try a simple breathing exercise together?",
                "I understand that feeling anxious can be really difficult. Let's take this one step at a time. What's been causing you the most worry?",
                "Stress and anxiety are tough to deal with. You're not alone in this. Sometimes talking through our worries can help lighten the load."
            ]
        elif any(word in message_lower for word in ["angry", "mad", "frustrated", "annoyed"]):
            responses = [
                "It sounds like you're feeling really frustrated. Those feelings are valid. What's been making you feel this way?",
                "Anger can be a powerful emotion. Thank you for sharing this with me. What's been triggering these feelings?",
                "I can hear the frustration in your message. It's okay to feel angry sometimes. Would you like to talk about what's bothering you?"
            ]
        elif any(word in message_lower for word in ["tired", "exhausted", "drained", "overwhelmed"]):
            responses = [
                "It sounds like you're really worn down. That must be exhausting. Have you been able to take care of yourself lately?",
                "Feeling overwhelmed is tough. You're doing the best you can. What's been taking up most of your energy?",
                "Being tired all the time can be really draining. Thank you for sharing this with me. What's been keeping you so busy or worried?"
            ]
        else:
            # General supportive responses
            responses = [
                "Thank you for sharing that with me. I'm here to listen. How are you feeling right now?",
                "I appreciate you opening up. It takes courage to reach out. What's been on your mind lately?",
                "I'm glad you're here. Sometimes it helps just to have someone listen. What would you like to talk about?",
                "I hear you. Your feelings are important and valid. Would you like to tell me more about what's going on?",
                "Thank you for trusting me with your thoughts. I'm here to support you. What's been weighing on your heart?"
            ]
        
        return random.choice(responses)
    
    async def text_to_speech(self, text: str) -> str:
        """Convert text to speech and return base64 audio"""
        try:
            if not GTTS_AVAILABLE:
                raise Exception("gTTS not available")
            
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
        """Simple crisis detection based on keywords"""
        text_lower = text.lower()
        crisis_keywords = ["suicide", "kill myself", "end my life", "hurt myself", "self harm", "not worth living", "better off dead"]
        return any(keyword in text_lower for keyword in crisis_keywords)

# Global model manager instance
model_manager = ModelManager()
