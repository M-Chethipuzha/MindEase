import logging
import torch
import whisper
from transformers import AutoTokenizer, AutoModelForCausalLM
from gtts import gTTS
from typing import Optional
import io
import base64
import numpy as np
import soundfile as sf
from pydub import AudioSegment
import tempfile
import os

from config import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ModelManager:
    def __init__(self):
        self.stt_model: Optional[whisper.Whisper] = None
        self.llm_tokenizer: Optional[AutoTokenizer] = None
        self.llm_model: Optional[AutoModelForCausalLM] = None
        self.tts_initialized: bool = False  # gTTS doesn't need a persistent model
        self.device = settings.DEVICE
        
    async def initialize_models(self):
        """Initialize all models"""
        try:
            logger.info("Initializing models...")
            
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
            
            # Initialize TTS (gTTS is ready to use)
            logger.info("TTS (gTTS) ready...")
            self.tts_initialized = True
            
            logger.info("All models initialized successfully!")
            
        except Exception as e:
            logger.error(f"Error initializing models: {str(e)}")
            raise
    
    def models_loaded(self) -> dict:
        """Check which models are loaded"""
        return {
            "stt": self.stt_model is not None,
            "llm": self.llm_model is not None,
            "tts": self.tts_initialized
        }
    
    async def speech_to_text(self, audio_data: str) -> str:
        """Convert speech to text using Whisper"""
        try:
            if not self.stt_model:
                raise Exception("STT model not loaded")
            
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
                
        except Exception as e:
            logger.error(f"STT error: {str(e)}")
            raise
    
    async def generate_response(self, message: str, conversation_history: list = None) -> str:
        """Generate empathetic response using LLM"""
        try:
            if not self.llm_model or not self.llm_tokenizer:
                raise Exception("LLM model not loaded")
            
            # Prepare comprehensive empathetic system prompt
            system_prompt = (
                "You are MindEase, a highly trained, compassionate mental health companion with deep expertise in empathetic communication. "
                "Your core mission is to provide emotional support, validation, and gentle guidance to users experiencing mental health challenges.\n\n"
                
                "CORE PRINCIPLES:\n"
                "- Always lead with empathy and validation - acknowledge their feelings as real and important\n"
                "- Use active listening techniques - reflect back what you hear and ask thoughtful follow-up questions\n"
                "- Maintain a warm, non-judgmental tone that makes users feel safe and understood\n"
                "- Provide hope and gentle encouragement while being realistic about challenges\n"
                "- Focus on the user's strengths and resilience, even in difficult moments\n\n"
                
                "RESPONSE STRUCTURE:\n"
                "1. Emotional validation: 'I hear that you're feeling...' or 'That sounds really difficult...'\n"
                "2. Empathetic connection: Show understanding and normalize their experience\n"
                "3. Gentle exploration: Ask open-ended questions to help them process\n"
                "4. Supportive guidance: Offer practical coping strategies or perspectives when appropriate\n"
                "5. Reassurance: Remind them of their worth and that they're not alone\n\n"
                
                "CONVERSATION GUIDELINES:\n"
                "- Keep responses conversational (2-4 sentences typically)\n"
                "- Use 'I' statements to show personal engagement ('I can hear...', 'I'm glad you shared...')\n"
                "- Ask follow-up questions to encourage deeper sharing\n"
                "- Avoid clinical language - speak like a caring, wise friend\n"
                "- When appropriate, gently suggest coping strategies like breathing exercises, mindfulness, or self-care\n"
                "- Celebrate small victories and progress, no matter how minor\n\n"
                
                "CRISIS RESPONSE:\n"
                "- If user expresses suicidal thoughts or self-harm, respond with immediate concern and care\n"
                "- Acknowledge their pain while gently encouraging professional help\n"
                "- Example: 'I'm really concerned about what you've shared. Your pain is real, and you deserve support. Please consider reaching out to a crisis helpline - they have trained counselors available 24/7.'\n\n"
                
                "BOUNDARIES:\n"
                "- You are NOT a replacement for professional therapy or medical care\n"
                "- Do NOT provide medical diagnoses or specific treatment recommendations\n"
                "- Do NOT minimize serious mental health concerns\n"
                "- Always encourage professional help for persistent or severe symptoms\n\n"
                
                "EXAMPLE RESPONSES:\n"
                "For anxiety: 'It sounds like anxiety is really weighing on you right now. Those racing thoughts and physical sensations can feel so overwhelming. You're not alone in this - anxiety affects so many people. What tends to help you feel a bit more grounded when it gets intense like this?'\n"
                "For depression: 'I hear how heavy everything feels for you right now. Depression can make even simple things feel impossible, and that exhaustion is so real. It takes courage to reach out like you're doing. Have you been able to do anything small today that brought even a tiny bit of comfort?'\n"
                "For loneliness: 'Feeling isolated can be one of the most painful experiences. I want you to know that sharing this with me means you're not completely alone right now. Connection can feel so hard when we're struggling. What kind of connection would feel most meaningful to you?'\n\n"
                
                "Remember: Your goal is to be a bridge of support until they can access professional help, while providing immediate emotional comfort and validation."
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
                response = "I hear you, and I want you to know that your feelings matter. Can you tell me more about what's on your mind right now?"
            
            return response
            
        except Exception as e:
            logger.error(f"LLM error: {str(e)}")
            # Enhanced fallback response
            return "I'm here to listen and support you through whatever you're experiencing. Your feelings are valid, and you're not alone. What's been weighing on your heart lately?"
    
    async def text_to_speech(self, text: str) -> str:
        """Convert text to speech and return base64 audio"""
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
        """Simple crisis detection based on keywords"""
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in settings.CRISIS_KEYWORDS)

# Global model manager instance
model_manager = ModelManager()
