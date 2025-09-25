from fastapi import FastAPI, HTTPException, UploadFile, File, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
import uuid
from datetime import datetime
from typing import Dict, List
import asyncio
import logging

# Configure logging first
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from config import settings
from models import (
    AudioRequest, TextRequest, ChatResponse, Conversation, 
    ConversationMessage, HealthCheck, ErrorResponse
)

# Import AI models with priority: Ollama > Hugging Face > Simple
try:
    from ollama_ai_models import model_manager
    AI_TYPE = "ollama"
    logger.info("✅ Using Ollama AI models with TTS/STT")
except ImportError as e:
    logger.warning(f"⚠️ Ollama AI models not available: {e}")
    try:
        from ai_models import model_manager
        AI_TYPE = "huggingface"
        logger.info("✅ Using Hugging Face AI models")
    except ImportError as e:
        logger.warning(f"⚠️ Hugging Face AI models not available: {e}")
        from simple_ai_models import model_manager
        AI_TYPE = "simple"
        logger.info("📱 Using simple AI models")

# Create FastAPI app
app = FastAPI(
    title=settings.PROJECT_NAME,
    description=settings.DESCRIPTION,
    version=settings.VERSION,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory conversation storage (use database in production)
conversations: Dict[str, Conversation] = {}

@app.on_event("startup")
async def startup_event():
    """Initialize models on startup"""
    try:
        await model_manager.initialize_models()
        logger.info("Application startup complete")
    except Exception as e:
        logger.error(f"Failed to initialize models: {str(e)}")
        raise

@app.get("/health", response_model=HealthCheck)
async def health_check():
    """Health check endpoint"""
    return HealthCheck(
        status="healthy",
        version=settings.VERSION,
        models_loaded=model_manager.models_loaded(),
        timestamp=datetime.now(),
        ai_type=AI_TYPE
    )

@app.post("/api/v1/chat/text", response_model=ChatResponse)
async def chat_text(request: TextRequest):
    """Handle text-based chat"""
    try:
        conversation_id = request.conversation_id or str(uuid.uuid4())
        
        # Get or create conversation
        if conversation_id not in conversations:
            conversations[conversation_id] = Conversation(
                id=conversation_id,
                messages=[],
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
        
        conversation = conversations[conversation_id]
        
        # Add user message
        user_message = ConversationMessage(
            role="user",
            content=request.message,
            timestamp=datetime.now()
        )
        conversation.messages.append(user_message)
        
        # Check for crisis
        is_crisis = model_manager.detect_crisis(request.message)
        
        # Generate response
        conversation_history = [
            {"role": msg.role, "content": msg.content} 
            for msg in conversation.messages[-10:]  # Last 10 messages
        ]
        
        response_text = await model_manager.generate_response(
            request.message, 
            conversation_history[:-1]  # Exclude current message
        )
        
        # Add crisis resources if detected
        crisis_resources = None
        if is_crisis:
            response_text = (
                f"{response_text} I'm concerned about what you've shared. "
                f"Please know that you're not alone, and there are people who want to help. "
                f"Consider reaching out to a crisis hotline - they have trained counselors "
                f"available 24/7."
            )
            crisis_resources = settings.CRISIS_RESOURCES
        
        # Add assistant message
        assistant_message = ConversationMessage(
            role="assistant",
            content=response_text,
            timestamp=datetime.now()
        )
        conversation.messages.append(assistant_message)
        conversation.updated_at = datetime.now()
        
        return ChatResponse(
            response=response_text,
            conversation_id=conversation_id,
            timestamp=datetime.now(),
            is_crisis_detected=is_crisis,
            crisis_resources=crisis_resources
        )
        
    except Exception as e:
        logger.error(f"Chat error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/chat/voice", response_model=ChatResponse)
async def chat_voice(request: AudioRequest):
    """Handle voice-based chat"""
    try:
        # Convert speech to text
        message = await model_manager.speech_to_text(request.audio_data)
        
        if not message.strip():
            raise HTTPException(status_code=400, detail="No speech detected")
        
        # Process as text chat
        text_request = TextRequest(message=message)
        response = await chat_text(text_request)
        
        # Generate speech for response
        audio_data = await model_manager.text_to_speech(response.response)
        response.audio_url = f"data:audio/wav;base64,{audio_data}"
        
        return response
        
    except Exception as e:
        logger.error(f"Voice chat error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/conversation/{conversation_id}", response_model=Conversation)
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
                "id": conv.id,
                "created_at": conv.created_at,
                "updated_at": conv.updated_at,
                "message_count": len(conv.messages)
            }
            for conv in conversations.values()
        ]
    }

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    logger.error(f"Global exception: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            error="Internal server error",
            detail=str(exc),
            timestamp=datetime.now()
        ).dict()
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
