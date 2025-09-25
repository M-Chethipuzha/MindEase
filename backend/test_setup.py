#!/usr/bin/env python3
"""
Simple test script to verify MindEase dependencies are working
"""

def test_imports():
    """Test basic imports"""
    print("Testing imports...")
    
    try:
        import fastapi
        print("✅ FastAPI imported successfully")
    except ImportError as e:
        print(f"❌ FastAPI import failed: {e}")
    
    try:
        import uvicorn
        print("✅ Uvicorn imported successfully")
    except ImportError as e:
        print(f"❌ Uvicorn import failed: {e}")
    
    try:
        import transformers
        print("✅ Transformers imported successfully")
    except ImportError as e:
        print(f"❌ Transformers import failed: {e}")
    
    try:
        import torch
        print(f"✅ PyTorch imported successfully (version: {torch.__version__})")
    except ImportError as e:
        print(f"❌ PyTorch import failed: {e}")
    
    try:
        import whisper
        print("✅ OpenAI Whisper imported successfully")
    except ImportError as e:
        print(f"❌ Whisper import failed: {e}")
    
    try:
        from gtts import gTTS
        print("✅ gTTS imported successfully")
    except ImportError as e:
        print(f"❌ gTTS import failed: {e}")
    
    print("\nImport test completed!")

def test_basic_functionality():
    """Test basic functionality"""
    print("\nTesting basic functionality...")
    
    try:
        from gtts import gTTS
        import tempfile
        import os
        
        # Test TTS
        tts = gTTS(text="Hello, this is a test", lang='en')
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as temp_file:
            temp_path = temp_file.name
        
        tts.save(temp_path)
        
        if os.path.exists(temp_path):
            print("✅ gTTS functionality test passed")
            os.unlink(temp_path)
        else:
            print("❌ gTTS functionality test failed")
            
    except Exception as e:
        print(f"❌ gTTS functionality test failed: {e}")

if __name__ == "__main__":
    test_imports()
    test_basic_functionality()
    print("\n🎉 Test completed! If all tests passed, you're ready to run MindEase!")
