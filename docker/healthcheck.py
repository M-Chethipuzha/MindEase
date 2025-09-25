#!/usr/bin/env python3
"""
Health check script for MindEase Docker container
"""

import sys
import httpx
import asyncio
import json
import os

async def health_check():
    """Comprehensive health check for the MindEase application"""
    try:
        # Check backend health
        async with httpx.AsyncClient(timeout=10.0) as client:
            # Test backend API
            try:
                response = await client.get("http://127.0.0.1:8000/health")
                if response.status_code != 200:
                    print(f"❌ Backend unhealthy: HTTP {response.status_code}")
                    return False
                
                health_data = response.json()
                print(f"✅ Backend healthy - {health_data.get('status', 'unknown')}")
                
                # Check AI models
                models = health_data.get("models_loaded", {})
                ai_type = health_data.get("ai_type", "unknown")
                print(f"🤖 AI Type: {ai_type}")
                
                if not any(models.values()) and ai_type not in ["simple"]:
                    print("⚠️ Warning: No AI models loaded")
                    
            except Exception as e:
                print(f"❌ Backend check failed: {e}")
                return False
            
            # Test frontend (nginx)
            try:
                response = await client.get("http://127.0.0.1:80/")
                if response.status_code != 200:
                    print(f"❌ Frontend unhealthy: HTTP {response.status_code}")
                    return False
                print("✅ Frontend healthy")
            except Exception as e:
                print(f"❌ Frontend check failed: {e}")
                return False
            
            # Check Ollama connectivity
            try:
                response = await client.get("http://ollama:11434/api/tags")
                if response.status_code == 200:
                    print("✅ Ollama connection healthy")
                else:
                    print(f"⚠️ Ollama connection issues: HTTP {response.status_code}")
            except Exception as e:
                print(f"⚠️ Ollama connectivity check failed: {e}")
            
        return True
        
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False

async def main():
    """Main health check function"""
    print("🔍 MindEase Container Health Check")
    
    is_healthy = await health_check()
    
    if is_healthy:
        print("🎉 Container is healthy!")
        sys.exit(0)
    else:
        print("💥 Container is unhealthy!")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
