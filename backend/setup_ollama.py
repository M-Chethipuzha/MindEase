#!/usr/bin/env python3
"""
MindEase Setup Script
Helps install and configure Ollama for the MindEase backend
"""

import asyncio
import subprocess
import sys
import platform
import httpx
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class OllamaSetup:
    def __init__(self):
        self.ollama_url = "http://localhost:11434"
        self.recommended_models = [
            "llama3.2",      # Most balanced for conversations
            "llama3.1",      # Alternative option
            "mistral",       # Lightweight and fast
            "codellama",     # Good for technical conversations
        ]
    
    async def check_ollama_installed(self):
        """Check if Ollama is installed and running"""
        try:
            # Check if Ollama command is available
            result = subprocess.run(["ollama", "--version"], 
                                  capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                logger.info("✅ Ollama is installed")
                logger.info(f"Version: {result.stdout.strip()}")
                return True
            else:
                logger.warning("❌ Ollama command not found")
                return False
        except (subprocess.TimeoutExpired, FileNotFoundError) as e:
            logger.warning(f"❌ Ollama not found: {e}")
            return False
    
    async def check_ollama_running(self):
        """Check if Ollama server is running"""
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{self.ollama_url}/api/tags")
                if response.status_code == 200:
                    logger.info("✅ Ollama server is running")
                    return True
                else:
                    logger.warning(f"❌ Ollama server returned status {response.status_code}")
                    return False
        except Exception as e:
            logger.warning(f"❌ Ollama server not responding: {e}")
            return False
    
    async def list_available_models(self):
        """List available models on Ollama"""
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(f"{self.ollama_url}/api/tags")
                if response.status_code == 200:
                    data = response.json()
                    models = [model.get('name', '') for model in data.get('models', [])]
                    if models:
                        logger.info("📋 Available models:")
                        for model in models:
                            logger.info(f"  - {model}")
                        return models
                    else:
                        logger.info("📋 No models currently installed")
                        return []
                else:
                    logger.error("Failed to list models")
                    return []
        except Exception as e:
            logger.error(f"Error listing models: {e}")
            return []
    
    async def pull_model(self, model_name):
        """Pull a specific model"""
        try:
            logger.info(f"🔄 Pulling model: {model_name}")
            logger.info("This may take several minutes for the first time...")
            
            # Use subprocess to run ollama pull command
            process = subprocess.Popen(
                ["ollama", "pull", model_name],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                universal_newlines=True
            )
            
            # Stream output
            for line in process.stdout:
                print(f"  {line.strip()}")
            
            process.wait()
            
            if process.returncode == 0:
                logger.info(f"✅ Successfully pulled {model_name}")
                return True
            else:
                logger.error(f"❌ Failed to pull {model_name}")
                return False
                
        except Exception as e:
            logger.error(f"Error pulling model {model_name}: {e}")
            return False
    
    def print_installation_instructions(self):
        """Print OS-specific installation instructions"""
        os_name = platform.system().lower()
        
        logger.info("\n🔧 OLLAMA INSTALLATION INSTRUCTIONS")
        logger.info("="*50)
        
        if os_name == "windows":
            logger.info("For Windows:")
            logger.info("1. Download Ollama from: https://ollama.ai/download")
            logger.info("2. Run the installer")
            logger.info("3. Open Command Prompt or PowerShell")
            logger.info("4. Run: ollama serve")
            
        elif os_name == "darwin":  # macOS
            logger.info("For macOS:")
            logger.info("1. Download Ollama from: https://ollama.ai/download")
            logger.info("2. Install the .dmg file")
            logger.info("3. Ollama will start automatically")
            logger.info("   Or run in terminal: ollama serve")
            
        elif os_name == "linux":
            logger.info("For Linux:")
            logger.info("1. Run: curl -fsSL https://ollama.ai/install.sh | sh")
            logger.info("2. Start the service: ollama serve")
            logger.info("3. Or use systemd: sudo systemctl start ollama")
            
        else:
            logger.info("Visit https://ollama.ai/download for installation instructions")
        
        logger.info("\n📚 After installation:")
        logger.info("1. Run this setup script again")
        logger.info("2. Choose a model to download")
        logger.info("3. Start MindEase backend")
    
    def print_startup_instructions(self):
        """Print instructions for starting Ollama"""
        logger.info("\n🚀 TO START OLLAMA:")
        logger.info("="*30)
        logger.info("Open a new terminal and run:")
        logger.info("  ollama serve")
        logger.info("\nThen run this setup script again to install a model.")
    
    async def setup_interactive(self):
        """Interactive setup process"""
        logger.info("🤖 MindEase - Ollama Setup")
        logger.info("="*40)
        
        # Check if Ollama is installed
        installed = await self.check_ollama_installed()
        if not installed:
            self.print_installation_instructions()
            return False
        
        # Check if Ollama is running
        running = await self.check_ollama_running()
        if not running:
            self.print_startup_instructions()
            return False
        
        # List current models
        models = await self.list_available_models()
        
        # Check if we have any recommended models
        has_recommended = any(model.split(':')[0] in [m.split(':')[0] for m in self.recommended_models] 
                             for model in models)
        
        if has_recommended:
            logger.info("✅ You already have compatible models installed!")
            logger.info("MindEase is ready to use with Ollama.")
            return True
        
        # Suggest installing a model
        logger.info("\n🎯 RECOMMENDED MODELS FOR MINDEASE:")
        logger.info("="*45)
        for i, model in enumerate(self.recommended_models, 1):
            logger.info(f"{i}. {model} - Good for conversational AI")
        
        while True:
            try:
                choice = input(f"\nEnter number (1-{len(self.recommended_models)}) or model name (or 'skip'): ").strip()
                
                if choice.lower() == 'skip':
                    logger.info("Skipping model installation. You can install manually later.")
                    return True
                
                if choice.isdigit():
                    choice_num = int(choice)
                    if 1 <= choice_num <= len(self.recommended_models):
                        model_name = self.recommended_models[choice_num - 1]
                        success = await self.pull_model(model_name)
                        if success:
                            logger.info("\n✅ Setup complete! MindEase is ready to use with Ollama.")
                        return success
                    else:
                        logger.warning("Invalid choice. Please try again.")
                else:
                    # Treat as model name
                    success = await self.pull_model(choice)
                    if success:
                        logger.info("\n✅ Setup complete! MindEase is ready to use with Ollama.")
                    return success
                    
            except KeyboardInterrupt:
                logger.info("\nSetup cancelled.")
                return False
            except Exception as e:
                logger.error(f"Error: {e}")
                return False

async def main():
    """Main setup function"""
    setup = OllamaSetup()
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "check":
            installed = await setup.check_ollama_installed()
            running = await setup.check_ollama_running()
            if installed and running:
                await setup.list_available_models()
            
        elif command == "models":
            await setup.list_available_models()
            
        elif command == "pull" and len(sys.argv) > 2:
            model_name = sys.argv[2]
            await setup.pull_model(model_name)
            
        else:
            logger.info("Usage: python setup_ollama.py [check|models|pull <model_name>]")
            
    else:
        await setup.setup_interactive()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("\nSetup interrupted by user.")
    except Exception as e:
        logger.error(f"Setup failed: {e}")
