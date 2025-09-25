#!/usr/bin/env python3
"""
MindEase - Simple version for testing with minimal dependencies
"""

import sys
import os

# Add the backend directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uuid
from datetime import datetime
from typing import Dict, List
import logging
import random

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Simple in-memory conversation storage
conversations: Dict[str, dict] = {}

# Create FastAPI app
app = FastAPI(
    title="MindEase Simple",
    description="AI-powered mental health support chatbot (simplified version)",
    version="1.0.0-simple",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:8080", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_empathetic_response(message: str) -> str:
    """Generate empathetic responses without AI models"""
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
    elif any(word in message_lower for word in ["hello", "hi", "hey", "good morning", "good evening"]):
        responses = [
            "Hello! I'm MindEase, and I'm here to listen and support you. How are you feeling today?",
            "Hi there! Welcome to MindEase. I'm glad you're here. What's on your mind?",
            "Hello! It's good to meet you. I'm here to provide a compassionate ear. How can I support you today?"
        ]
    elif any(word in message_lower for word in ["thank", "thanks", "grateful"]):
        responses = [
            "You're very welcome. I'm glad I could be here for you. Is there anything else you'd like to talk about?",
            "Thank you for sharing with me. It takes courage to open up. How are you feeling now?",
            "I'm honored that you feel comfortable talking with me. You deserve support and kindness."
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

def detect_crisis(text: str) -> bool:
    """Simple crisis detection"""
    crisis_keywords = ["suicide", "kill myself", "end my life", "hurt myself", "self harm", "not worth living", "better off dead"]
    return any(keyword in text.lower() for keyword in crisis_keywords)

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": "1.0.0-simple",
        "models_loaded": {
            "stt": False,
            "llm": False,
            "tts": False,
            "fallback_mode": True
        },
        "timestamp": datetime.now()
    }

@app.post("/api/v1/chat/text")
async def chat_text(request: dict):
    """Handle text-based chat"""
    try:
        message = request.get("message", "")
        conversation_id = request.get("conversation_id") or str(uuid.uuid4())
        
        if not message.strip():
            raise HTTPException(status_code=400, detail="Message cannot be empty")
        
        # Get or create conversation
        if conversation_id not in conversations:
            conversations[conversation_id] = {
                "id": conversation_id,
                "messages": [],
                "created_at": datetime.now(),
                "updated_at": datetime.now()
            }
        
        conversation = conversations[conversation_id]
        
        # Add user message
        user_message = {
            "role": "user",
            "content": message,
            "timestamp": datetime.now()
        }
        conversation["messages"].append(user_message)
        
        # Check for crisis
        is_crisis = detect_crisis(message)
        
        # Generate response
        response_text = get_empathetic_response(message)
        
        # Add crisis resources if detected
        crisis_resources = None
        if is_crisis:
            response_text += "\n\nIf you're in immediate danger, please call emergency services or reach out to a crisis hotline."
            crisis_resources = {
                "us": {
                    "hotline": "988",
                    "text": "Text HOME to 741741",
                    "website": "https://suicidepreventionlifeline.org"
                },
                "international": {
                    "website": "https://findahelpline.com"
                }
            }
        
        # Add assistant message
        assistant_message = {
            "role": "assistant",
            "content": response_text,
            "timestamp": datetime.now()
        }
        conversation["messages"].append(assistant_message)
        conversation["updated_at"] = datetime.now()
        
        return {
            "response": response_text,
            "conversation_id": conversation_id,
            "timestamp": datetime.now(),
            "is_crisis_detected": is_crisis,
            "crisis_resources": crisis_resources,
            "audio_url": None  # No audio in simple mode
        }
        
    except Exception as e:
        logger.error(f"Chat error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/chat/voice")
async def chat_voice(request: dict):
    """Handle voice-based chat (simplified)"""
    return {
        "response": "Voice chat is not available in simple mode. Please type your message instead.",
        "conversation_id": str(uuid.uuid4()),
        "timestamp": datetime.now(),
        "is_crisis_detected": False,
        "crisis_resources": None,
        "audio_url": None
    }

@app.get("/api/v1/conversation/{conversation_id}")
async def get_conversation(conversation_id: str):
    """Get conversation history"""
    if conversation_id not in conversations:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    return conversations[conversation_id]

@app.delete("/api/v1/conversation/{conversation_id}")
async def delete_conversation(conversation_id: str):
    """Delete conversation"""
    if conversation_id not in conversations:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    del conversations[conversation_id]
    return {"message": "Conversation deleted successfully"}

@app.get("/api/v1/conversations")
async def list_conversations():
    """List all conversations"""
    return {
        "conversations": [
            {
                "id": conv["id"],
                "created_at": conv["created_at"],
                "updated_at": conv["updated_at"],
                "message_count": len(conv["messages"])
            }
            for conv in conversations.values()
        ]
    }

if __name__ == "__main__":
    import uvicorn
    print("🧠 Starting MindEase Simple Mode...")
    print("📝 This version works without heavy AI dependencies")
    print("🌐 Access the app at: http://localhost:8000")
    print("📚 API docs at: http://localhost:8000/docs")
    
    uvicorn.run(
        "main_simple:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
