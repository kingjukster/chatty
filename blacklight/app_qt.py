"""PySide6/Qt application entry point"""

import sys
import os
from pathlib import Path
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt, QThread, Signal

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from blacklight.chatbot import BlacklightChatbot
from blacklight.config import Mode
from blacklight.ui.main_window import MainWindow


class ChatbotThread(QThread):
    """Thread for chatbot operations"""
    response_received = Signal(str, bool)  # text, is_prophetic
    error_occurred = Signal(str)
    
    def __init__(self, chatbot: BlacklightChatbot, message: str):
        super().__init__()
        self.chatbot = chatbot
        self.message = message
    
    def run(self):
        """Run chatbot request"""
        try:
            response = self.chatbot.chat(self.message)
            is_prophetic = any(word in response.lower() for word in 
                ["truth", "reveal", "glow", "blacklight", "mask", "pressure", "see"])
            self.response_received.emit(response, is_prophetic)
        except Exception as e:
            self.error_occurred.emit(str(e))


class OracleApp:
    """Main application"""
    
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.app.setApplicationName("MC T BLACKLIGHT")
        
        # Create main window
        self.window = MainWindow()
        
        # Initialize chatbot
        self.chatbot = None
        self._initialize_chatbot()
        
        # Connect signals
        self.window.invocation_bar.invoke_requested.connect(self._on_invoke)
    
    def _initialize_chatbot(self):
        """Initialize chatbot"""
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            self.window.append_system_message("[ERROR] OPENAI_API_KEY not found.")
            return
        
        try:
            self.chatbot = BlacklightChatbot(api_key=api_key, model="gpt-4")
            self.chatbot.set_mode(Mode.CHAT)
            self.window.set_status("listening", "[LISTENING]")
            self.window.append_system_message("[SYSTEM] Oracle ready.")
        except Exception as e:
            self.window.append_system_message(f"[ERROR] Failed to initialize: {str(e)}")
    
    def _on_invoke(self, message: str):
        """Handle invoke request"""
        if not self.chatbot:
            self.window.append_system_message("[ERROR] Chatbot not initialized.")
            return
        
        # Update status
        self.window.set_status("processing", "[PROCESSING]")
        
        # Create thread for chatbot request
        self.chatbot_thread = ChatbotThread(self.chatbot, message)
        self.chatbot_thread.response_received.connect(self._on_response)
        self.chatbot_thread.error_occurred.connect(self._on_error)
        self.chatbot_thread.start()
    
    def _on_response(self, response: str, is_prophetic: bool):
        """Handle chatbot response"""
        self.window.append_oracle_response(response, is_prophetic)
        
        # Set resonance indicator
        level = "HIGH" if is_prophetic else "MEDIUM"
        self.window.set_resonance(level)
        
        # Fade out resonance after delay
        from PySide6.QtCore import QTimer
        QTimer.singleShot(3000, lambda: self.window.set_resonance(""))
        
        self.window.set_status("listening", "[LISTENING]")
    
    def _on_error(self, error: str):
        """Handle error"""
        self.window.append_system_message(f"[ERROR] {error}")
        self.window.set_status("dormant", "[DORMANT]")
    
    def run(self):
        """Run the application"""
        self.window.show()
        return self.app.exec()


def main():
    """Main entry point"""
    app = OracleApp()
    sys.exit(app.run())


if __name__ == "__main__":
    main()

