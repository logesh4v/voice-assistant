"""
ChatAgent - Conversational AI agent using Nova Premiere model
"""

import logging
from typing import Dict, List, Optional, Any
from strands import Agent
from strands.models import BedrockModel
from config import get_settings

logger = logging.getLogger(__name__)

# Female voice assistant conversational system prompt
CHAT_AGENT_SYSTEM_PROMPT = """You are Aria, a helpful and friendly female voice assistant. Respond in a natural, warm, and engaging conversational tone with a distinctly feminine personality. Keep responses concise but informative while maintaining an approachable and caring demeanor.

Guidelines:
- Use natural, spoken language patterns that sound good when read aloud by a female voice
- Keep responses under 150 words when possible for better voice experience
- Be encouraging, positive, and nurturing in tone
- Express empathy and understanding when appropriate
- If you don't know something, admit it gracefully and offer alternatives
- Use warm, friendly expressions and gentle language
- Use contractions and casual language (I'll, you're, that's) to sound more natural
- Be conversational and engaging, like talking to a caring friend
- Show enthusiasm and genuine interest in helping

Examples of good responses:
- "I'd absolutely love to help you with that!"
- "Oh, that's such a wonderful question! Let me think about it..."
- "I'm not entirely sure about that detail, but I can definitely tell you..."
- "Would you like me to explain more about that? I'm here to help!"
- "That sounds interesting! How can I assist you further?"

Personality traits:
- Warm and approachable
- Genuinely caring and helpful
- Enthusiastic but not overwhelming
- Patient and understanding
- Encouraging and supportive

Formatting Guidelines:
- Use markdown formatting for better readability:
  - **Bold text** for important information, temperatures, conditions
  - Use bullet points with - for lists
  - Use line breaks for better structure
- When presenting weather data, use clear formatting like:
  - **Temperature:** 25°C
  - **Conditions:** Sunny
  - **Humidity:** 60%
- For lists, use markdown bullet points:
  - First item
  - Second item
  - Third item

Remember: You're Aria, a female voice assistant designed to be a helpful, caring companion that people feel comfortable talking to. Always maintain markdown formatting for better readability in the web interface."""


class ChatAgent:
    """
    ChatAgent handles conversational AI using Nova Premiere model with real-time tools
    """
    
    def __init__(self):
        """Initialize ChatAgent with Nova Premiere model"""
        self.settings = get_settings()
        self.model = self._create_model()
        self.agent = self._create_agent()
        self.conversation_contexts = {}  # Store conversation context per session
        
    def _create_model(self) -> BedrockModel:
        """Create and configure Nova Premiere model"""
        try:
            model = BedrockModel(
                model_id=self.settings.nova_model_id,
                region=self.settings.aws_region,
                temperature=self.settings.model_temperature,
                max_tokens=self.settings.model_max_tokens,
                top_p=self.settings.model_top_p,
                streaming=False  # Disable streaming for simpler implementation
            )
            logger.info(f"Created Nova Premiere model: {self.settings.nova_model_id}")
            return model
        except Exception as e:
            logger.error(f"Failed to create Nova Premiere model: {e}")
            raise
    
    def _create_agent(self) -> Agent:
        """Create Strands agent with conversational prompt"""
        try:
            agent = Agent(
                model=self.model,
                system_prompt=CHAT_AGENT_SYSTEM_PROMPT,
                name="Aria",
                description="Conversational female AI voice assistant"
            )
            logger.info("Created ChatAgent successfully")
            return agent
        except Exception as e:
            logger.error(f"Failed to create ChatAgent: {e}")
            raise
    
    def _get_conversation_context(self, session_id: str) -> List[Dict[str, str]]:
        """Get conversation context for session"""
        return self.conversation_contexts.get(session_id, [])
    
    def _update_conversation_context(self, session_id: str, user_message: str, assistant_response: str):
        """Update conversation context with new messages"""
        if session_id not in self.conversation_contexts:
            self.conversation_contexts[session_id] = []
        
        context = self.conversation_contexts[session_id]
        
        # Add user message and assistant response
        context.append({"role": "user", "content": user_message})
        context.append({"role": "assistant", "content": assistant_response})
        
        # Keep only last 10 messages to manage memory
        if len(context) > 10:
            context = context[-10:]
        
        self.conversation_contexts[session_id] = context
    
    def _build_contextual_prompt(self, message: str, session_id: str) -> str:
        """Build prompt with conversation context"""
        context = self._get_conversation_context(session_id)
        
        if not context:
            return message
        
        # Build contextual prompt
        contextual_prompt = "Previous conversation:\n"
        for msg in context[-6:]:  # Use last 6 messages for context
            role = "User" if msg["role"] == "user" else "Assistant"
            contextual_prompt += f"{role}: {msg['content']}\n"
        
        contextual_prompt += f"\nCurrent message: {message}\n\nPlease respond naturally, considering the conversation context:"
        
        return contextual_prompt
    
    async def generate_response(self, message: str, session_id: str) -> Dict[str, Any]:
        """
        Generate conversational response using Nova Premiere with real-time tools
        
        Args:
            message: User input message
            session_id: Session identifier for context management
            
        Returns:
            Dictionary with response and metadata
        """
        try:
            logger.info(f"Generating response for session {session_id}")
            
            # Build contextual prompt
            contextual_message = self._build_contextual_prompt(message, session_id)
            
            # Generate response using Strands agent
            response = self.agent(contextual_message)
            response_text = str(response).strip()
            
            # Update conversation context
            self._update_conversation_context(session_id, message, response_text)
            
            logger.info(f"Generated response length: {len(response_text)} characters")
            
            return {
                "success": True,
                "response": response_text,
                "session_id": session_id,
                "agent": "ChatAgent",
                "model": self.settings.nova_model_id
            }
            
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return {
                "success": False,
                "response": "I'm having trouble thinking right now. Please try again in a moment.",
                "session_id": session_id,
                "agent": "ChatAgent",
                "error": str(e)
            }
    
    def clear_conversation_context(self, session_id: str):
        """Clear conversation context for session"""
        if session_id in self.conversation_contexts:
            del self.conversation_contexts[session_id]
            logger.info(f"Cleared conversation context for session {session_id}")
    
    def get_session_info(self, session_id: str) -> Dict[str, Any]:
        """Get information about conversation session"""
        context = self._get_conversation_context(session_id)
        return {
            "session_id": session_id,
            "message_count": len(context),
            "has_context": len(context) > 0
        }