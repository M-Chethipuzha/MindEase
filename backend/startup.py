#!/usr/bin/env python3
"""
MindEase Backend Startup Script
Handles initialization, model loading, and system validation
"""

import asyncio
import sys
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def startup_checks():
    """Perform comprehensive startup checks"""
    logger.info("🚀 MindEase Backend - Starting up...")
    
    try:
        # Import configuration
        from config import settings
        logger.info(f"✅ Configuration loaded - {settings.PROJECT_NAME} v{settings.VERSION}")
        
        # Try to import AI models in order of preference
        model_manager = None
        ai_type = "unknown"
        
        # Try Ollama first
        try:
            from ollama_ai_models import model_manager
            ai_type = "ollama"
            logger.info("🤖 Using Ollama AI models")
        except ImportError as e:
            logger.warning(f"⚠️ Ollama models not available: {e}")
            
            # Try Hugging Face models
            try:
                from ai_models import model_manager
                ai_type = "huggingface"
                logger.info("🤗 Using Hugging Face AI models")
            except ImportError as e:
                logger.warning(f"⚠️ Hugging Face models not available: {e}")
                
                # Fall back to simple models
                try:
                    from simple_ai_models import model_manager
                    ai_type = "simple"
                    logger.info("📱 Using simple rule-based AI models")
                except ImportError as e:
                    logger.error(f"❌ No AI models available: {e}")
                    return False
        
        # Initialize models
        logger.info("🔄 Initializing AI models...")
        await model_manager.initialize_models()
        
        # Check model status
        models_status = model_manager.models_loaded()
        logger.info("📊 Model Status:")
        for model_type, loaded in models_status.items():
            status = "✅" if loaded else "❌"
            logger.info(f"  {status} {model_type.upper()}: {'Loaded' if loaded else 'Not Available'}")
        
        # Ollama-specific checks
        if ai_type == "ollama":
            # Check if Ollama server is accessible
            import httpx
            try:
                async with httpx.AsyncClient(timeout=5.0) as client:
                    response = await client.get(f"{settings.OLLAMA_URL}/api/tags")
                    if response.status_code == 200:
                        data = response.json()
                        available_models = [model.get('name', '') for model in data.get('models', [])]
                        logger.info(f"🎯 Ollama models available: {available_models}")
                        
                        # Check if our preferred model is available
                        if settings.OLLAMA_MODEL in available_models or any(settings.OLLAMA_MODEL in model for model in available_models):
                            logger.info(f"✅ Target model '{settings.OLLAMA_MODEL}' is available")
                        else:
                            logger.warning(f"⚠️ Target model '{settings.OLLAMA_MODEL}' not found")
                            logger.info("💡 Run 'python setup_ollama.py' to install models")
                    else:
                        logger.warning(f"⚠️ Ollama server responded with status {response.status_code}")
            except Exception as e:
                logger.warning(f"⚠️ Could not connect to Ollama server: {e}")
                logger.info("💡 Make sure Ollama is running: 'ollama serve'")
        
        # Test basic functionality
        logger.info("🧪 Testing basic functionality...")
        test_message = "Hello, this is a test message"
        test_response = await model_manager.generate_response(test_message)
        
        if test_response and len(test_response.strip()) > 0:
            logger.info("✅ AI response generation working")
            logger.info(f"   Sample response: {test_response[:100]}...")
        else:
            logger.warning("⚠️ AI response generation may have issues")
        
        logger.info(f"🎉 MindEase backend initialized successfully with {ai_type.upper()} AI!")
        return True
        
    except Exception as e:
        logger.error(f"❌ Startup failed: {e}")
        return False

async def main():
    """Main startup function"""
    success = await startup_checks()
    
    if success:
        logger.info("\n" + "="*60)
        logger.info("🌟 MindEase Backend Ready!")
        logger.info("="*60)
        logger.info("Next steps:")
        logger.info("1. Start the server: python main.py")
        logger.info("2. Open frontend at: http://localhost:3000")
        logger.info("3. Test health endpoint: http://localhost:8000/health")
        logger.info("="*60 + "\n")
        
        # Ask if user wants to start the server
        try:
            start_server = input("Start the server now? (y/n): ").strip().lower()
            if start_server in ['y', 'yes']:
                import uvicorn
                from main import app
                
                logger.info("🚀 Starting MindEase server...")
                uvicorn.run(
                    app,
                    host="127.0.0.1",
                    port=8000,
                    log_level="info",
                    reload=False
                )
        except KeyboardInterrupt:
            logger.info("\nStartup cancelled by user.")
    else:
        logger.error("\n" + "="*60)
        logger.error("❌ MindEase Backend Startup Failed!")
        logger.error("="*60)
        logger.error("Troubleshooting steps:")
        logger.error("1. Check dependencies: pip install -r requirements.txt")
        logger.error("2. For Ollama: python setup_ollama.py")
        logger.error("3. Check logs above for specific errors")
        logger.error("="*60 + "\n")
        sys.exit(1)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("\nStartup interrupted by user.")
    except Exception as e:
        logger.error(f"Startup script failed: {e}")
        sys.exit(1)
