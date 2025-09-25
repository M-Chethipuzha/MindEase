import logging
import base64
import tempfile
import os
from typing import Optional
from gtts import gTTS
import io

from config import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SimpleModelManager:
    """Simplified model manager for basic functionality without heavy AI dependencies"""
    
    def __init__(self):
        self.models_initialized = False
        
    async def initialize_models(self):
        """Initialize simple models (just TTS for now)"""
        try:
            logger.info("Initializing simple models...")
            self.models_initialized = True
            logger.info("Simple models initialized successfully!")
        except Exception as e:
            logger.error(f"Error initializing models: {str(e)}")
            raise
    
    def models_loaded(self) -> dict:
        """Check which models are loaded"""
        return {
            "stt": False,  # Not implemented in simple version
            "llm": False,  # Not implemented in simple version  
            "tts": True    # Using gTTS
        }
    
    async def speech_to_text(self, audio_data: str) -> str:
        """Simple STT - returns placeholder for now"""
        # In a real implementation, you could use a simple STT service
        return "I heard your voice message. (Speech-to-text not yet implemented in simple mode)"
    
    async def generate_response(self, message: str, conversation_history: list = None) -> str:
        """Generate detailed empathetic response using enhanced rule-based approach"""
        try:
            message_lower = message.lower()
            
            # Check conversation history for context
            previous_topics = []
            if conversation_history:
                for msg in conversation_history[-3:]:  # Look at last 3 messages
                    if msg.get('role') == 'user':
                        content = msg.get('content', '').lower()
                        if any(word in content for word in ["sad", "depressed", "down"]):
                            previous_topics.append("sadness")
                        elif any(word in content for word in ["anxious", "anxiety", "worried"]):
                            previous_topics.append("anxiety")
                        elif any(word in content for word in ["angry", "mad", "frustrated"]):
                            previous_topics.append("anger")
            
            # Context-aware follow-up responses
            if previous_topics and any(word in message_lower for word in ["better", "worse", "same", "still"]):
                if "sadness" in previous_topics:
                    return ("I appreciate you sharing how you're feeling now compared to earlier. Healing isn't linear, and it's completely "
                           "normal for our emotions to fluctuate - sometimes we feel a bit better, sometimes things feel harder again. "
                           "What matters is that you're continuing to check in with yourself and reach out. How has this conversation been "
                           "for you so far? Is there anything specific that's been helpful or that you'd like to explore more?")
                elif "anxiety" in previous_topics:
                    return ("Thank you for the update on how your anxiety is feeling. It takes a lot of self-awareness to notice these changes "
                           "in yourself. Remember that anxiety often comes in waves - sometimes it's more manageable, sometimes it feels overwhelming. "
                           "You're building resilience each time you acknowledge what you're feeling. What's one small thing that has helped you "
                           "feel even slightly more grounded today?")
            
            # Enhanced rule-based responses with more detail and empathy
            if any(word in message_lower for word in ["hello", "hi", "hey", "good morning", "good afternoon"]):
                return ("Hello there! I'm so glad you've reached out today. I'm MindEase, and I'm here to provide a safe, "
                       "non-judgmental space where you can share whatever is on your mind. Whether you're having a tough day "
                       "or just need someone to listen, I'm here for you. How are you feeling in this moment?")
            
            elif any(word in message_lower for word in ["sad", "depressed", "down", "blue", "hopeless", "empty"]):
                return ("I can hear the sadness in your words, and I want you to know that what you're feeling is completely valid. "
                       "Depression and sadness can feel so heavy and overwhelming - like you're carrying a weight that others can't see. "
                       "It takes real courage to reach out when you're feeling this way. You're not alone in this struggle, even though "
                       "it might feel that way right now. What's been the hardest part of your day today?")
            
            elif any(word in message_lower for word in ["anxious", "anxiety", "worried", "stress", "panic", "overwhelmed"]):
                return ("I can sense the anxiety and stress you're carrying, and I want you to know that those feelings are so real and valid. "
                       "When anxiety hits, it can feel like your mind is racing and your body is on high alert - it's exhausting. "
                       "You're incredibly brave for acknowledging these feelings instead of pushing them away. Right now, you're safe, "
                       "and we can take this one moment at a time. Would it help to try some slow, deep breathing together, or would you "
                       "prefer to talk about what's been triggering these anxious feelings?")
            
            elif any(word in message_lower for word in ["angry", "mad", "frustrated", "irritated", "furious"]):
                return ("I can feel the intensity of your anger and frustration, and I want you to know that these feelings are completely "
                       "understandable and valid. Sometimes anger is our way of protecting ourselves when we feel hurt, unheard, or overwhelmed. "
                       "It's actually healthy that you're acknowledging these emotions rather than bottling them up. Anger often has important "
                       "information for us about our boundaries and values. What's been building up to make you feel this way?")
            
            elif any(word in message_lower for word in ["lonely", "alone", "isolated", "disconnected", "nobody"]):
                return ("The loneliness you're describing sounds so painful, and I'm deeply sorry you're feeling so isolated right now. "
                       "Loneliness can be one of the most difficult emotions to bear - it can make us feel invisible and forgotten. "
                       "But please know that by sharing this with me, you're not completely alone in this moment. Your feelings matter, "
                       "and you matter. Sometimes loneliness comes even when we're surrounded by people, because we don't feel truly seen "
                       "or understood. What kind of connection would feel most meaningful to you right now?")
            
            elif any(word in message_lower for word in ["tired", "exhausted", "drained", "burned out", "overwhelmed"]):
                return ("I can hear how absolutely drained and exhausted you're feeling, and that kind of deep tiredness - especially emotional "
                       "exhaustion - is so real and valid. When we're running on empty, everything can feel harder than usual. Your mind and "
                       "body are sending you important signals that you need rest and care. It's not weakness; it's wisdom to recognize when "
                       "you need to slow down. Have you been able to give yourself any gentle care lately, even in small ways?")
            
            elif any(word in message_lower for word in ["scared", "afraid", "fear", "terrified", "worried"]):
                return ("I can sense the fear you're carrying, and I want you to know that feeling scared doesn't make you weak - it makes you "
                       "human. Fear often shows up when we're facing uncertainty or when something important to us feels threatened. "
                       "Right now, in this moment, you're safe here with me. Sometimes when we're afraid, it helps to ground ourselves "
                       "in the present moment. Can you tell me what's been making you feel most afraid lately?")
            
            elif any(word in message_lower for word in ["help", "support", "don't know what to do"]):
                return ("I'm so proud of you for reaching out and asking for support - that takes real strength and self-awareness. "
                       "Recognizing when we need help is actually a sign of wisdom, not weakness. You don't have to figure everything "
                       "out on your own. I'm here to listen, to sit with you in whatever you're going through, and to help you explore "
                       "your feelings without judgment. What feels most overwhelming or confusing for you right now?")
            
            elif any(word in message_lower for word in ["can't sleep", "insomnia", "nightmares", "sleep"]):
                return ("Sleep troubles can be so exhausting and frustrating, especially when your mind won't let you rest. When we're "
                       "dealing with stress, anxiety, or difficult emotions, our sleep often suffers first. Your body and mind need "
                       "that restorative time, and it's understandable that you're concerned about this. Sometimes our racing thoughts "
                       "or worries keep us awake. What's been going through your mind when you're trying to fall asleep?")
            
            elif "thank" in message_lower:
                return ("You're so very welcome, and thank you for trusting me with your feelings. It means a lot that you've opened up "
                       "and shared what you're going through. Please remember that taking care of your mental health is one of the most "
                       "important things you can do, and you're showing real courage by reaching out. I'm honored to be part of your "
                       "support system, even in this small way.")
            
            elif any(word in message_lower for word in ["worthless", "useless", "failure", "hate myself"]):
                return ("I hear you expressing some really painful thoughts about yourself, and my heart goes out to you. Those harsh, "
                       "critical voices in our heads can feel so real and convincing, but they're not the truth about who you are. "
                       "You are inherently valuable and worthy of love and care, even when you can't feel that right now. Depression "
                       "and difficult times can distort how we see ourselves. You reached out today, which shows strength and self-care. "
                       "What would you say to a dear friend who was feeling this way about themselves?")
            
            else:
                # Enhanced generic empathetic response
                return ("Thank you for sharing that with me. I can sense that you're going through something significant, and I want you "
                       "to know that whatever you're feeling is valid and important. Sometimes it's hard to put our emotions into words, "
                       "and that's completely okay. I'm here to listen without judgment and to support you however I can. You don't have "
                       "to face whatever you're dealing with alone. What's been on your heart or mind lately that you'd like to talk about?")
                
        except Exception as e:
            logger.error(f"Response generation error: {str(e)}")
            return ("I'm here to listen and support you through whatever you're experiencing. Your feelings are valid and important, "
                   "and you deserve compassion and care. What's been weighing on your mind or heart today?")
    
    async def text_to_speech(self, text: str) -> str:
        """Convert text to speech using gTTS and return base64 audio"""
        try:
            # Create a temporary file for the audio
            with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as temp_file:
                temp_path = temp_file.name
            
            try:
                # Generate speech using gTTS
                tts = gTTS(text=text, lang='en', slow=False)
                tts.save(temp_path)
                
                # Read the generated audio and encode to base64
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
model_manager = SimpleModelManager()
