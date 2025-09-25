from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime

class AudioRequest(BaseModel):
    audio_data: str  # Base64 encoded audio
    format: str = "wav"

class TextRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    audio_url: Optional[str] = None
    conversation_id: str
    timestamp: datetime
    is_crisis_detected: bool = False
    crisis_resources: Optional[Dict[str, Any]] = None

class ConversationMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime
    audio_url: Optional[str] = None

class Conversation(BaseModel):
    id: str
    messages: List[ConversationMessage]
    created_at: datetime
    updated_at: datetime

class HealthCheck(BaseModel):
    status: str
    version: str
    models_loaded: Dict[str, bool]
    timestamp: datetime
    ai_type: Optional[str] = None

class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
    timestamp: datetime
