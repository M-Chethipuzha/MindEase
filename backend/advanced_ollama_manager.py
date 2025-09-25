#!/usr/bin/env python3
"""
Advanced Ollama Model Manager for MindEase
Manages LLM, TTS, and STT models with Ollama integration
"""

import asyncio
import subprocess
import sys
import logging
import httpx
from typing import List, Dict, Optional
import json

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class AdvancedOllamaManager:
    def __init__(self):
        self.ollama_url = "http://localhost:11434"
        
        # Categorized model recommendations
        self.llm_models = {
            "conversational": [
                "llama3.2",           # Best balance for conversations
                "llama3.1", 
                "neural-chat",        # Optimized for chat
                "phi3",               # Microsoft's efficient model
            ],
            "lightweight": [
                "mistral",            # Fast and efficient
                "gemma",              # Google's lightweight model
                "qwen",               # Alibaba's efficient model
            ],
            "specialized": [
                "codellama",          # Technical conversations
                "llama2-uncensored",  # More open responses
                "vicuna",             # High-quality responses
            ]
        }
        
        # Experimental TTS/STT models (future Ollama features)
        self.experimental_models = {
            "tts": [
                "xtts",               # Experimental TTS
                "bark",               # Voice generation
                "tortoise-tts",       # High-quality TTS
            ],
            "stt": [
                "whisper",            # Speech recognition
                "wav2vec2",           # Facebook's STT
            ]
        }
        
        # Model size information (approximate)
        self.model_sizes = {
            "llama3.2": "2.0GB",
            "llama3.1": "4.7GB", 
            "mistral": "4.1GB",
            "neural-chat": "3.8GB",
            "phi3": "2.2GB",
            "codellama": "3.8GB",
            "gemma": "1.7GB",
            "qwen": "1.9GB",
            "vicuna": "4.2GB",
        }
    
    async def check_ollama_status(self) -> Dict[str, any]:
        """Get comprehensive Ollama status"""
        status = {
            "running": False,
            "version": None,
            "models": [],
            "memory_usage": None,
            "gpu_available": False
        }
        
        try:
            # Check if Ollama is running
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{self.ollama_url}/api/tags")
                if response.status_code == 200:
                    status["running"] = True
                    data = response.json()
                    status["models"] = [model.get('name', '') for model in data.get('models', [])]
                    
                    # Try to get version info
                    try:
                        version_response = await client.get(f"{self.ollama_url}/api/version")
                        if version_response.status_code == 200:
                            status["version"] = version_response.json().get("version", "unknown")
                    except:
                        pass
        
        except Exception as e:
            logger.debug(f"Ollama status check failed: {e}")
        
        return status
    
    async def recommend_models(self, use_case: str = "mental_health") -> List[str]:
        """Recommend models based on use case and system resources"""
        recommendations = []
        
        if use_case == "mental_health":
            # Prioritize empathetic and conversational models
            recommendations = [
                "llama3.2",      # Best balance
                "neural-chat",   # Chat optimized
                "phi3",          # Efficient
                "mistral",       # Fast fallback
            ]
        elif use_case == "lightweight":
            recommendations = [
                "phi3",
                "gemma", 
                "qwen",
                "mistral"
            ]
        elif use_case == "high_quality":
            recommendations = [
                "llama3.1",
                "vicuna",
                "llama3.2",
                "neural-chat"
            ]
        
        return recommendations
    
    async def install_model(self, model_name: str, progress_callback=None) -> bool:
        """Install a model with progress tracking"""
        try:
            logger.info(f"🔄 Installing model: {model_name}")
            size = self.model_sizes.get(model_name, "Unknown size")
            logger.info(f"📦 Model size: {size}")
            logger.info("⏳ This may take several minutes...")
            
            # Start the pull process
            process = subprocess.Popen(
                ["ollama", "pull", model_name],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                universal_newlines=True
            )
            
            # Stream output with progress
            for line in process.stdout:
                line = line.strip()
                if line:
                    if progress_callback:
                        progress_callback(line)
                    else:
                        print(f"  {line}")
            
            process.wait()
            
            if process.returncode == 0:
                logger.info(f"✅ Successfully installed {model_name}")
                return True
            else:
                logger.error(f"❌ Failed to install {model_name}")
                return False
                
        except Exception as e:
            logger.error(f"Error installing model {model_name}: {e}")
            return False
    
    async def remove_model(self, model_name: str) -> bool:
        """Remove a model to free up space"""
        try:
            logger.info(f"🗑️ Removing model: {model_name}")
            
            result = subprocess.run(
                ["ollama", "rm", model_name],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0:
                logger.info(f"✅ Successfully removed {model_name}")
                return True
            else:
                logger.error(f"❌ Failed to remove {model_name}: {result.stderr}")
                return False
                
        except Exception as e:
            logger.error(f"Error removing model {model_name}: {e}")
            return False
    
    async def test_model(self, model_name: str) -> Dict[str, any]:
        """Test a model's performance and capabilities"""
        test_results = {
            "model": model_name,
            "available": False,
            "response_time": None,
            "response_quality": None,
            "empathy_score": None
        }
        
        try:
            test_prompt = "I'm feeling anxious about starting a new job tomorrow. Can you help me?"
            
            import time
            start_time = time.time()
            
            # Test the model
            async with httpx.AsyncClient(timeout=30.0) as client:
                payload = {
                    "model": model_name,
                    "prompt": test_prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.7,
                        "max_tokens": 100
                    }
                }
                
                response = await client.post(
                    f"{self.ollama_url}/api/generate",
                    json=payload
                )
                
                if response.status_code == 200:
                    result = response.json()
                    response_text = result.get("response", "")
                    
                    test_results["available"] = True
                    test_results["response_time"] = time.time() - start_time
                    test_results["response_quality"] = len(response_text.split())
                    
                    # Simple empathy scoring
                    empathy_keywords = ["understand", "feel", "sorry", "help", "support", "anxiety", "nervous"]
                    empathy_count = sum(1 for word in empathy_keywords if word in response_text.lower())
                    test_results["empathy_score"] = empathy_count / len(empathy_keywords)
                    
                    logger.info(f"✅ Model {model_name} test successful")
                    logger.info(f"   Response time: {test_results['response_time']:.2f}s")
                    logger.info(f"   Empathy score: {test_results['empathy_score']:.2f}")
                else:
                    logger.warning(f"⚠️ Model {model_name} test failed: {response.status_code}")
                    
        except Exception as e:
            logger.error(f"Error testing model {model_name}: {e}")
        
        return test_results
    
    async def optimize_for_mindease(self) -> None:
        """Optimize Ollama setup specifically for MindEase"""
        logger.info("🔧 Optimizing Ollama for MindEase...")
        
        status = await self.check_ollama_status()
        
        if not status["running"]:
            logger.error("❌ Ollama is not running. Please start it first.")
            return
        
        # Get recommended models
        recommended = await self.recommend_models("mental_health")
        installed_models = status["models"]
        
        logger.info("🎯 MindEase Optimization Results:")
        logger.info("="*50)
        
        # Check which recommended models are installed
        for model in recommended:
            if any(model in installed for installed in installed_models):
                logger.info(f"✅ {model} - Already installed")
            else:
                logger.info(f"❌ {model} - Not installed")
                
                # Ask if user wants to install
                try:
                    install = input(f"Install {model} ({self.model_sizes.get(model, 'Unknown size')})? (y/n): ").strip().lower()
                    if install in ['y', 'yes']:
                        await self.install_model(model)
                except KeyboardInterrupt:
                    logger.info("\nOptimization cancelled.")
                    return
        
        logger.info("\n🎉 MindEase optimization complete!")
    
    def print_model_info(self) -> None:
        """Print detailed model information"""
        logger.info("\n📋 OLLAMA MODELS FOR MINDEASE")
        logger.info("="*60)
        
        for category, models in self.llm_models.items():
            logger.info(f"\n🏷️ {category.upper()} MODELS:")
            for model in models:
                size = self.model_sizes.get(model, "Unknown")
                logger.info(f"  • {model:<20} ({size})")
        
        logger.info(f"\n🧪 EXPERIMENTAL TTS/STT MODELS:")
        for category, models in self.experimental_models.items():
            logger.info(f"  {category.upper()}: {', '.join(models)}")
        
        logger.info(f"\n💡 RECOMMENDATIONS:")
        logger.info(f"  • Start with: llama3.2 (best balance)")
        logger.info(f"  • For speed: mistral or phi3")
        logger.info(f"  • For quality: llama3.1 or neural-chat")
        logger.info(f"  • For low memory: gemma or qwen")

async def main():
    """Main model management function"""
    manager = AdvancedOllamaManager()
    
    if len(sys.argv) < 2:
        # Interactive mode
        logger.info("🤖 Advanced Ollama Manager for MindEase")
        logger.info("="*50)
        
        while True:
            print("\nOptions:")
            print("1. Check Ollama status")
            print("2. Show model recommendations")
            print("3. Install recommended models")
            print("4. Test a model")
            print("5. Remove a model")
            print("6. Optimize for MindEase")
            print("7. Show model information")
            print("0. Exit")
            
            try:
                choice = input("\nEnter choice (0-7): ").strip()
                
                if choice == "0":
                    break
                elif choice == "1":
                    status = await manager.check_ollama_status()
                    print(f"\nOllama Status: {'Running' if status['running'] else 'Not Running'}")
                    if status['running']:
                        print(f"Version: {status.get('version', 'Unknown')}")
                        print(f"Installed models: {status['models']}")
                elif choice == "2":
                    recommendations = await manager.recommend_models("mental_health")
                    print(f"\nRecommended models for MindEase: {recommendations}")
                elif choice == "3":
                    await manager.optimize_for_mindease()
                elif choice == "4":
                    model = input("Enter model name to test: ").strip()
                    if model:
                        results = await manager.test_model(model)
                        print(f"\nTest results: {json.dumps(results, indent=2)}")
                elif choice == "5":
                    model = input("Enter model name to remove: ").strip()
                    if model:
                        await manager.remove_model(model)
                elif choice == "6":
                    await manager.optimize_for_mindease()
                elif choice == "7":
                    manager.print_model_info()
                else:
                    print("Invalid choice. Please try again.")
                    
            except KeyboardInterrupt:
                logger.info("\nExiting...")
                break
            except Exception as e:
                logger.error(f"Error: {e}")
    
    else:
        # Command line mode
        command = sys.argv[1]
        
        if command == "status":
            status = await manager.check_ollama_status()
            print(json.dumps(status, indent=2))
        elif command == "install" and len(sys.argv) > 2:
            model_name = sys.argv[2]
            await manager.install_model(model_name)
        elif command == "test" and len(sys.argv) > 2:
            model_name = sys.argv[2]
            results = await manager.test_model(model_name)
            print(json.dumps(results, indent=2))
        elif command == "optimize":
            await manager.optimize_for_mindease()
        elif command == "info":
            manager.print_model_info()
        else:
            print("Usage: python advanced_ollama_manager.py [status|install <model>|test <model>|optimize|info]")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("\nOperation cancelled by user.")
    except Exception as e:
        logger.error(f"Manager failed: {e}")
