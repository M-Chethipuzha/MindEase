#!/usr/bin/env python3
"""
Backend debugging script for Docker deployment
"""

import sys
import os
import traceback

def test_imports():
    """Test all critical imports"""
    print("🔍 Testing Python imports...")
    
    import_tests = [
        ("sys", "import sys"),
        ("os", "import os"),
        ("fastapi", "from fastapi import FastAPI"),
        ("uvicorn", "import uvicorn"),
        ("pydantic", "from pydantic import BaseModel"),
        ("pydantic_settings", "from pydantic_settings import BaseSettings"),
        ("httpx", "import httpx"),
        ("logging", "import logging"),
        ("asyncio", "import asyncio"),
        ("uuid", "import uuid"),
        ("datetime", "from datetime import datetime"),
        ("typing", "from typing import Optional, List, Dict"),
    ]
    
    for name, import_stmt in import_tests:
        try:
            exec(import_stmt)
            print(f"✅ {name}")
        except ImportError as e:
            print(f"❌ {name}: {e}")
        except Exception as e:
            print(f"⚠️ {name}: {e}")

def test_app_imports():
    """Test application-specific imports"""
    print("\n🔍 Testing application imports...")
    
    # Add current directory to path
    current_dir = os.path.dirname(os.path.abspath(__file__))
    if current_dir not in sys.path:
        sys.path.insert(0, current_dir)
    
    app_imports = [
        ("config", "from config import settings"),
        ("models", "from models import TextRequest, ChatResponse"),
        ("simple_ai_models", "from simple_ai_models import model_manager"),
    ]
    
    for name, import_stmt in app_imports:
        try:
            exec(import_stmt)
            print(f"✅ {name}")
        except ImportError as e:
            print(f"❌ {name}: {e}")
            traceback.print_exc()
        except Exception as e:
            print(f"⚠️ {name}: {e}")
            traceback.print_exc()

def test_advanced_imports():
    """Test advanced AI model imports"""
    print("\n🔍 Testing advanced AI imports...")
    
    advanced_imports = [
        ("ollama_ai_models", "from ollama_ai_models import model_manager"),
        ("ai_models", "from ai_models import model_manager"),
    ]
    
    for name, import_stmt in advanced_imports:
        try:
            exec(import_stmt)
            print(f"✅ {name}")
        except ImportError as e:
            print(f"❌ {name}: {e}")
        except Exception as e:
            print(f"⚠️ {name}: {e}")

def test_main_app():
    """Test main application startup"""
    print("\n🔍 Testing main application...")
    
    try:
        from main import app
        print("✅ Main app imported successfully")
        
        # Test configuration
        from config import settings
        print(f"✅ Project: {settings.PROJECT_NAME}")
        print(f"✅ Version: {settings.VERSION}")
        
    except Exception as e:
        print(f"❌ Main app import failed: {e}")
        traceback.print_exc()

def main():
    """Main debugging function"""
    print("🚀 MindEase Backend Debug Script")
    print("=" * 50)
    
    print(f"Python version: {sys.version}")
    print(f"Current directory: {os.getcwd()}")
    print(f"Python path: {sys.path}")
    print()
    
    test_imports()
    test_app_imports()
    test_advanced_imports()
    test_main_app()
    
    print("\n" + "=" * 50)
    print("🎉 Debug complete!")

if __name__ == "__main__":
    main()
