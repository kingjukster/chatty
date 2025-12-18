"""Core BlacklightChatbot class"""

import os
from typing import List, Optional, Dict, Any

try:
    from dotenv import load_dotenv
    load_dotenv()  # Load .env file if it exists
except ImportError:
    pass  # python-dotenv is optional

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

from blacklight.config import (
    Mode,
    Intensity,
    RhymeScheme,
    Cleanliness,
    DEFAULT_INTENSITY,
    DEFAULT_RHYME_DENSITY,
    DEFAULT_SCHEME,
    DEFAULT_CLEANLINESS,
    DEFAULT_MODE,
)
from blacklight.prompts import load_system_prompt, build_system_prompt_with_controls
from blacklight.rag import RAGSystem


class BlacklightChatbot:
    """MC T Blacklight chatbot with mode support and RAG integration"""
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "gpt-4",
        enable_rag: bool = False,
        rag_system: Optional[RAGSystem] = None,
    ):
        """
        Initialize the chatbot.
        
        Args:
            api_key: OpenAI API key (defaults to OPENAI_API_KEY env var)
            model: OpenAI model to use
            enable_rag: Whether to enable RAG retrieval
            rag_system: Optional RAGSystem instance (created if not provided and enable_rag=True)
        """
        if OpenAI is None:
            raise ImportError(
                "openai package is required. Install with: pip install openai"
            )
        
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError(
                "OpenAI API key required. Set OPENAI_API_KEY env var or pass api_key"
            )
        
        self.client = OpenAI(api_key=self.api_key)
        self.model = model
        self.enable_rag = enable_rag
        self.rag_system = rag_system
        
        if enable_rag and rag_system is None:
            self.rag_system = RAGSystem()
        
        # Conversation history
        self.conversation_history: List[Dict[str, str]] = []
        
        # Current style controls
        self.mode = DEFAULT_MODE
        self.intensity = DEFAULT_INTENSITY
        self.rhyme_density = DEFAULT_RHYME_DENSITY
        self.scheme = DEFAULT_SCHEME
        self.cleanliness = DEFAULT_CLEANLINESS
    
    def set_mode(self, mode: Mode | str):
        """Set the operational mode"""
        if isinstance(mode, str):
            mode = Mode(mode.lower())
        self.mode = mode
    
    def set_style_controls(
        self,
        intensity: Optional[Intensity | str] = None,
        rhyme_density: Optional[int] = None,
        scheme: Optional[RhymeScheme | str] = None,
        cleanliness: Optional[Cleanliness | str] = None,
    ):
        """Update style controls"""
        if intensity is not None:
            if isinstance(intensity, str):
                intensity = Intensity(intensity.lower())
            self.intensity = intensity
        
        if rhyme_density is not None:
            if not 0 <= rhyme_density <= 3:
                raise ValueError("rhyme_density must be between 0 and 3")
            self.rhyme_density = rhyme_density
        
        if scheme is not None:
            if isinstance(scheme, str):
                scheme = RhymeScheme(scheme.lower().replace("-", "_"))
            self.scheme = scheme
        
        if cleanliness is not None:
            if isinstance(cleanliness, str):
                cleanliness = Cleanliness(cleanliness.lower())
            self.cleanliness = cleanliness
    
    def _get_rag_context(self, query: str) -> Optional[str]:
        """Retrieve RAG context if enabled"""
        if not self.enable_rag or not self.rag_system:
            return None
        
        try:
            chunks = self.rag_system.retrieve(
                query=query,
                mode=self.mode.value,
                max_chunks=5,
            )
            
            if not chunks:
                return None
            
            context_text = "\n\n".join([
                f"[BLACKLIGHT CONTEXT — REFERENCE ONLY]\n{chunk['content']}"
                for chunk in chunks
            ])
            
            return context_text
        except Exception as e:
            # Fail silently, continue without RAG
            print(f"RAG retrieval failed: {e}")
            return None
    
    def _build_messages(
        self,
        user_message: str,
        rag_context: Optional[str] = None,
    ) -> List[Dict[str, str]]:
        """Build the message list for the API call"""
        # Build system prompt with current controls
        system_prompt = build_system_prompt_with_controls(
            mode=self.mode.value,
            intensity=self.intensity.value,
            rhyme_density=self.rhyme_density,
            scheme=self.scheme.value.replace("_", "-"),
            cleanliness=self.cleanliness.value,
        )
        
        messages = [
            {"role": "system", "content": system_prompt}
        ]
        
        # Add RAG context if available
        if rag_context:
            messages.append({
                "role": "system",
                "content": f"Additional context:\n{rag_context}\n\nUse this as reference only, do not quote verbatim.",
            })
        
        # Add conversation history
        messages.extend(self.conversation_history)
        
        # Add current user message
        messages.append({"role": "user", "content": user_message})
        
        return messages
    
    def chat(
        self,
        message: str,
        reset_history: bool = False,
    ) -> str:
        """
        Send a message and get a response.
        
        Args:
            message: User message
            reset_history: If True, clear conversation history before this message
        
        Returns:
            Assistant response
        """
        if reset_history:
            self.conversation_history = []
        
        # Get RAG context
        rag_context = self._get_rag_context(message) if self.enable_rag else None
        
        # Build messages
        messages = self._build_messages(message, rag_context)
        
        # Call OpenAI API
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,  # Adjustable based on intensity
            )
            
            assistant_message = response.choices[0].message.content
            
            # Update conversation history
            self.conversation_history.append({"role": "user", "content": message})
            self.conversation_history.append(
                {"role": "assistant", "content": assistant_message}
            )
            
            return assistant_message
        
        except Exception as e:
            raise RuntimeError(f"Failed to get response from OpenAI: {e}")
    
    def reset(self):
        """Reset conversation history"""
        self.conversation_history = []
    
    def get_conversation_history(self) -> List[Dict[str, str]]:
        """Get the current conversation history"""
        return self.conversation_history.copy()

