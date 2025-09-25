import os
from typing import Optional, List
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # API Configuration
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "MindEase"
    VERSION: str = "1.0.0"
    DESCRIPTION: str = "AI-powered mental health support chatbot"
    
    # CORS - simplified to avoid JSON parsing issues
    BACKEND_CORS_ORIGINS: str = "http://localhost:3000,http://localhost:8080,*"
    
    # Models Configuration
    LLM_MODEL: str = "microsoft/DialoGPT-medium"
    STT_MODEL: str = "openai/whisper-tiny"
    TTS_MODEL: str = "espnet/kan-bayashi_ljspeech_vits"
    
    # Device Configuration
    DEVICE: str = "cpu"  # Change to "cuda" if GPU available
    
    # Audio Configuration
    SAMPLE_RATE: int = 16000
    AUDIO_FORMAT: str = "wav"
    
    # Ollama Configuration
    OLLAMA_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3.2"
    OLLAMA_TIMEOUT: int = 30
    
    # TTS/STT Configuration
    USE_TTS: bool = True
    USE_STT: bool = True
    TTS_SPEED: float = 1.0
    TTS_LANGUAGE: str = "en"
    STT_MODEL_SIZE: str = "tiny"  # Whisper model size: tiny, base, small, medium, large
    
    # Additional TTS/STT Settings
    tts_engine: str = "gtts"
    max_audio_length: int = 30
    audio_quality: str = "medium"
    
    # Extended Ollama Configuration
    ollama_temperature: float = 0.7
    ollama_top_p: float = 0.9
    ollama_top_k: int = 40
    ollama_max_tokens: int = 200
    ollama_context_length: int = 2048
    ollama_num_predict: int = 200
    ollama_num_ctx: int = 2048
    ollama_num_thread: int = 4
    ollama_num_gpu: int = 0
    ollama_memory_limit: str = "4GB"
    ollama_swap_size: str = "2GB"
    
    # Security
    SECRET_KEY: str = "your-secret-key-here-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # File Upload
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB
    UPLOAD_DIR: str = "uploads"
    
    # Crisis Detection Keywords
    CRISIS_KEYWORDS: List[str] = [
        "suicide", "kill myself", "end my life", "hurt myself", 
        "self harm", "not worth living", "better off dead"
    ]
    
    # Additional Crisis Keywords
    additional_crisis_keywords: str = "hopeless,worthless,give up,no point in living"
    
    # Emergency Resources
    CRISIS_RESOURCES: dict = {
        "us": {
            "hotline": "988",
            "text": "Text HOME to 741741",
            "website": "https://suicidepreventionlifeline.org"
        },
        "international": {
            "website": "https://findahelpline.com"
        }
    }
    
    @property
    def cors_origins(self) -> List[str]:
        """Convert CORS origins string to list"""
        return [origin.strip() for origin in self.BACKEND_CORS_ORIGINS.split(",")]
    
    @property
    def all_crisis_keywords(self) -> List[str]:
        """Get all crisis keywords including additional ones"""
        additional = [kw.strip() for kw in self.additional_crisis_keywords.split(",")]
        return self.CRISIS_KEYWORDS + additional

    class Config:
        env_file = ".env"

settings = Settings()
