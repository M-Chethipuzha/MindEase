#!/usr/bin/env python3
"""
Docker health check for MindEase backend with Ollama support
"""

import sys
import httpx
import asyncio
import json

async def health_check():
    """Perform health check on the MindEase backend"""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            # Check backend health endpoint
            response = await client.get("http://localhost:8000/health")
            
            if response.status_code == 200:
                health_data = response.json()
                
                # Check if models are loaded
                models_loaded = health_data.get("models_loaded", {})
                ai_type = health_data.get("ai_type", "unknown")
                
                print(f"✅ Backend healthy - AI Type: {ai_type}")
                print(f"📊 Models: {json.dumps(models_loaded, indent=2)}")
                
                # Consider healthy if at least one AI system is working
                if any(models_loaded.values()) or ai_type == "simple":
                    return True
                else:
                    print("❌ No AI models loaded")
                    return False
            else:
                print(f"❌ Health check failed: HTTP {response.status_code}")
                return False
                
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False

async def main():
    """Main health check function"""
    is_healthy = await health_check()
    
    if is_healthy:
        print("🎉 Container is healthy!")
        sys.exit(0)
    else:
        print("💥 Container is unhealthy!")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
