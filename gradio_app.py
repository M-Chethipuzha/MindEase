import gradio as gr
import asyncio
import logging
from datetime import datetime
import uuid

# Import our AI models
from backend.ai_models import ModelManager
from backend.config import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize model manager
model_manager = ModelManager()

class MindEaseGradio:
    def __init__(self):
        self.conversation_history = []
        self.conversation_id = str(uuid.uuid4())
        
    async def initialize(self):
        """Initialize the models"""
        try:
            await model_manager.initialize_models()
            logger.info("Models initialized successfully!")
            return "✅ MindEase is ready to chat!"
        except Exception as e:
            logger.error(f"Failed to initialize models: {str(e)}")
            return f"❌ Error initializing models: {str(e)}"
    
    def chat_response(self, message, history):
        """Handle chat response"""
        if not message.strip():
            return history, ""
        
        try:
            # Run async function in sync context
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            response = loop.run_until_complete(self._async_chat_response(message))
            loop.close()
            
            # Update history
            history.append([message, response])
            
            return history, ""
            
        except Exception as e:
            logger.error(f"Chat error: {str(e)}")
            error_response = "I'm sorry, I'm having some technical difficulties. Please try again."
            history.append([message, error_response])
            return history, ""
    
    async def _async_chat_response(self, message):
        """Async chat response handler"""
        # Check for crisis
        is_crisis = model_manager.detect_crisis(message)
        
        # Generate response
        response = await model_manager.generate_response(
            message, self.conversation_history[-10:]  # Last 10 messages
        )
        
        # Add crisis resources if detected
        if is_crisis:
            response += "\n\n🆘 **Crisis Support Resources:**\n"
            response += "- **US**: Call 988 (Suicide & Crisis Lifeline)\n"
            response += "- **US**: Text HOME to 741741 (Crisis Text Line)\n"
            response += "- **International**: Visit https://findahelpline.com\n"
            response += "\n*Please reach out to emergency services if you're in immediate danger.*"
        
        # Update conversation history
        self.conversation_history.extend([
            {"role": "user", "content": message},
            {"role": "assistant", "content": response}
        ])
        
        return response

# Initialize the app
mindease_app = MindEaseGradio()

# Create Gradio interface
def create_interface():
    with gr.Blocks(
        title="MindEase - AI Mental Health Companion",
        theme=gr.themes.Soft(),
        css="""
        .gradio-container {
            max-width: 800px !important;
            margin: auto !important;
        }
        .chat-message {
            padding: 10px;
            margin: 5px 0;
            border-radius: 10px;
        }
        .disclaimer {
            background: #fff3cd;
            border: 1px solid #ffeaa7;
            border-radius: 5px;
            padding: 15px;
            margin: 10px 0;
            color: #856404;
        }
        """
    ) as demo:
        
        gr.Markdown("""
        # 🧠 MindEase - Your AI Mental Health Companion
        
        Welcome to MindEase! I'm here to provide a compassionate, listening ear and emotional support. 
        While I'm not a replacement for professional therapy, I'm here to help you process your thoughts and feelings.
        """)
        
        # Disclaimer
        gr.Markdown("""
        <div class="disclaimer">
        <strong>⚠️ Important:</strong> MindEase provides emotional support but is not a replacement for professional therapy. 
        In crisis situations, please contact emergency services or a crisis hotline immediately.
        </div>
        """)
        
        # Initialize button
        init_btn = gr.Button("Initialize MindEase", variant="primary")
        init_status = gr.Textbox(label="Status", value="Click 'Initialize MindEase' to start")
        
        # Chat interface
        chatbot = gr.Chatbot(
            label="Chat with MindEase",
            height=400,
            show_label=True,
            container=True,
            visible=False
        )
        
        msg = gr.Textbox(
            label="Your message",
            placeholder="Type your message here... I'm here to listen.",
            lines=2,
            visible=False
        )
        
        submit_btn = gr.Button("Send Message", variant="primary", visible=False)
        clear_btn = gr.Button("Clear Conversation", variant="secondary", visible=False)
        
        # Crisis resources
        gr.Markdown("""
        ### 🆘 Crisis Resources
        
        **United States:**
        - 🔐 National Suicide Prevention Lifeline: **988**
        - 💬 Crisis Text Line: Text **HOME** to **741741**
        
        **International:**
        - 🌍 Find local crisis resources: [findahelpline.com](https://findahelpline.com)
        
        **Emergency:** Always call local emergency services (911, 112, etc.) for immediate danger.
        """)
        
        # About section
        with gr.Accordion("About MindEase", open=False):
            gr.Markdown("""
            **MindEase** is an AI-powered mental health support chatbot designed to provide empathetic, 
            conversational support for users facing stress, anxiety, or loneliness.
            
            **Features:**
            - 🤖 Empathetic conversations using advanced AI
            - 🆘 Automatic crisis detection with resource links
            - 🔒 Privacy-focused design
            - 💬 Natural language processing
            
            **Technology:**
            - Microsoft DialoGPT for conversational AI
            - Custom prompt engineering for mental health support
            - Crisis keyword detection
            - Built with Gradio and Hugging Face
            
            **Remember:** This is a supportive tool, but professional help should always be sought for serious mental health concerns.
            """)
        
        # Event handlers
        async def initialize_models():
            status = await mindease_app.initialize()
            if "✅" in status:
                return (
                    status,
                    gr.update(visible=True),  # chatbot
                    gr.update(visible=True),  # msg
                    gr.update(visible=True),  # submit_btn
                    gr.update(visible=True),  # clear_btn
                    gr.update(visible=False)  # init_btn
                )
            else:
                return (
                    status,
                    gr.update(visible=False),
                    gr.update(visible=False),
                    gr.update(visible=False),
                    gr.update(visible=False),
                    gr.update(visible=True)
                )
        
        def clear_conversation():
            mindease_app.conversation_history = []
            mindease_app.conversation_id = str(uuid.uuid4())
            return [], ""
        
        # Wire up events
        init_btn.click(
            initialize_models,
            outputs=[init_status, chatbot, msg, submit_btn, clear_btn, init_btn]
        )
        
        msg.submit(
            mindease_app.chat_response,
            inputs=[msg, chatbot],
            outputs=[chatbot, msg]
        )
        
        submit_btn.click(
            mindease_app.chat_response,
            inputs=[msg, chatbot],
            outputs=[chatbot, msg]
        )
        
        clear_btn.click(
            clear_conversation,
            outputs=[chatbot, msg]
        )
    
    return demo

# Create and launch the interface
if __name__ == "__main__":
    demo = create_interface()
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=True,
        show_api=False,
        show_error=True
    )
