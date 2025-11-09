"""
VoiceAssistantOrchestrator - Multi-agent coordination for voice assistant
"""

import logging
import asyncio
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from .chat_agent import ChatAgent
from .safety_agent import SafetyAgent
from utils import generate_session_id, sanitize_input
from config import get_settings

logger = logging.getLogger(__name__)


@dataclass
class ConversationSession:
    """Conversation session data"""
    session_id: str
    created_at: datetime
    last_activity: datetime
    message_count: int = 0
    context: Dict[str, Any] = field(default_factory=dict)
    
    def update_activity(self):
        """Update last activity timestamp"""
        self.last_activity = datetime.now()
        self.message_count += 1


@dataclass
class ProcessingResult:
    """Result of message processing"""
    success: bool
    response: str
    safety_status: str  # "safe", "filtered", "error"
    processing_time: float
    session_id: str
    agent_responses: Dict[str, str] = field(default_factory=dict)
    error_details: Optional[str] = None
    violation_type: Optional[str] = None


class VoiceAssistantOrchestrator:
    """
    Orchestrates multi-agent processing for voice assistant interactions
    """
    
    def __init__(self):
        """Initialize orchestrator with agents and session management"""
        self.settings = get_settings()
        self.chat_agent = ChatAgent()
        self.safety_agent = SafetyAgent()
        self.sessions: Dict[str, ConversationSession] = {}
        
        # Start session cleanup task
        self._cleanup_task = None
        self._start_session_cleanup()
        
        logger.info("VoiceAssistantOrchestrator initialized")
    
    def _start_session_cleanup(self):
        """Start background task for session cleanup"""
        async def cleanup_sessions():
            while True:
                try:
                    await asyncio.sleep(300)  # Check every 5 minutes
                    await self._cleanup_expired_sessions()
                except Exception as e:
                    logger.error(f"Error in session cleanup: {e}")
        
        # Note: In a real application, you'd want to properly manage this task
        # For now, we'll just log that cleanup would happen
        logger.info("Session cleanup task would be started in production")
    
    async def _cleanup_expired_sessions(self):
        """Remove expired sessions"""
        current_time = datetime.now()
        timeout_delta = timedelta(seconds=self.settings.session_timeout)
        
        expired_sessions = []
        for session_id, session in self.sessions.items():
            if current_time - session.last_activity > timeout_delta:
                expired_sessions.append(session_id)
        
        for session_id in expired_sessions:
            await self._remove_session(session_id)
            logger.info(f"Removed expired session: {session_id}")
    
    def _get_or_create_session(self, session_id: Optional[str] = None) -> ConversationSession:
        """Get existing session or create new one"""
        if session_id and session_id in self.sessions:
            session = self.sessions[session_id]
            session.update_activity()
            return session
        
        # Create new session
        new_session_id = session_id or generate_session_id()
        session = ConversationSession(
            session_id=new_session_id,
            created_at=datetime.now(),
            last_activity=datetime.now()
        )
        
        self.sessions[new_session_id] = session
        logger.info(f"Created new session: {new_session_id}")
        return session
    
    async def _remove_session(self, session_id: str):
        """Remove session and clean up agent contexts"""
        if session_id in self.sessions:
            # Clear conversation context in chat agent
            self.chat_agent.clear_conversation_context(session_id)
            
            # Remove session
            del self.sessions[session_id]
            logger.info(f"Removed session: {session_id}")
    
    async def process_message(self, message: str, session_id: Optional[str] = None) -> ProcessingResult:
        """
        Process user message through multi-agent pipeline
        
        Args:
            message: User input message
            session_id: Optional session identifier
            
        Returns:
            ProcessingResult with response and metadata
        """
        start_time = datetime.now()
        
        try:
            # Sanitize input
            sanitized_message = sanitize_input(message)
            if not sanitized_message:
                return ProcessingResult(
                    success=False,
                    response="I didn't receive any message. Could you please try again?",
                    safety_status="error",
                    processing_time=0.0,
                    session_id=session_id or "unknown",
                    error_details="Empty or invalid message"
                )
            
            # Get or create session
            session = self._get_or_create_session(session_id)
            
            logger.info(f"Processing message for session {session.session_id}: {sanitized_message[:50]}...")
            
            # Step 1: Generate response using ChatAgent
            chat_result = await self.chat_agent.generate_response(
                sanitized_message, 
                session.session_id
            )
            
            if not chat_result["success"]:
                processing_time = (datetime.now() - start_time).total_seconds()
                return ProcessingResult(
                    success=False,
                    response=chat_result["response"],
                    safety_status="error",
                    processing_time=processing_time,
                    session_id=session.session_id,
                    agent_responses={"chat_agent": chat_result["response"]},
                    error_details=chat_result.get("error", "ChatAgent error")
                )
            
            # Step 2: Validate response using SafetyAgent
            safety_result = await self.safety_agent.validate_response(
                chat_result["response"],
                sanitized_message,
                session.session_id
            )
            
            # Calculate processing time
            processing_time = (datetime.now() - start_time).total_seconds()
            
            # Build final result
            result = ProcessingResult(
                success=safety_result["success"],
                response=safety_result["response"],
                safety_status=safety_result["safety_status"],
                processing_time=processing_time,
                session_id=session.session_id,
                agent_responses={
                    "chat_agent": chat_result["response"],
                    "safety_agent": safety_result["response"]
                },
                violation_type=safety_result.get("violation_type")
            )
            
            logger.info(f"Message processed successfully for session {session.session_id} "
                       f"in {processing_time:.2f}s - Status: {safety_result['safety_status']}")
            
            return result
            
        except Exception as e:
            processing_time = (datetime.now() - start_time).total_seconds()
            logger.error(f"Error processing message: {e}")
            
            return ProcessingResult(
                success=False,
                response="I'm having trouble processing your request right now. Please try again.",
                safety_status="error",
                processing_time=processing_time,
                session_id=session_id or "unknown",
                error_details=str(e)
            )
    
    async def clear_conversation(self, session_id: str) -> Dict[str, Any]:
        """
        Clear conversation history for session
        
        Args:
            session_id: Session identifier
            
        Returns:
            Operation result
        """
        try:
            if session_id in self.sessions:
                # Clear chat agent context
                self.chat_agent.clear_conversation_context(session_id)
                
                # Reset session message count
                self.sessions[session_id].message_count = 0
                self.sessions[session_id].update_activity()
                
                logger.info(f"Cleared conversation for session {session_id}")
                
                return {
                    "success": True,
                    "message": "Conversation cleared successfully",
                    "session_id": session_id
                }
            else:
                return {
                    "success": False,
                    "message": "Session not found",
                    "session_id": session_id
                }
                
        except Exception as e:
            logger.error(f"Error clearing conversation: {e}")
            return {
                "success": False,
                "message": "Error clearing conversation",
                "session_id": session_id,
                "error": str(e)
            }
    
    def get_session_info(self, session_id: str) -> Dict[str, Any]:
        """Get information about session"""
        if session_id not in self.sessions:
            return {
                "exists": False,
                "session_id": session_id
            }
        
        session = self.sessions[session_id]
        chat_info = self.chat_agent.get_session_info(session_id)
        
        return {
            "exists": True,
            "session_id": session_id,
            "created_at": session.created_at.isoformat(),
            "last_activity": session.last_activity.isoformat(),
            "message_count": session.message_count,
            "has_conversation_context": chat_info["has_context"],
            "conversation_messages": chat_info["message_count"]
        }
    
    def get_system_health(self) -> Dict[str, Any]:
        """Get system health information"""
        try:
            safety_stats = self.safety_agent.get_safety_stats()
            
            return {
                "status": "healthy",
                "active_sessions": len(self.sessions),
                "total_safety_incidents": safety_stats["total_incidents"],
                "safety_violation_types": safety_stats["violation_types"],
                "agents": {
                    "chat_agent": "active",
                    "safety_agent": "active"
                },
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            logger.error(f"Error getting system health: {e}")
            return {
                "status": "error",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }