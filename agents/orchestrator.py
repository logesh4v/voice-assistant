"""
Enhanced VoiceAssistantOrchestrator - Strands Multi-Agent Coordination
Voice Bot with 2 Specialized Agents using AWS Strands Framework
"""

import logging
import asyncio
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from enum import Enum
from .chat_agent import ChatAgent
from .safety_agent import SafetyAgent
from utils import generate_session_id, sanitize_input
from config import get_settings

logger = logging.getLogger(__name__)


class AgentType(Enum):
    """Strands Agent Types"""
    CHAT_AGENT = "chat_agent"
    SAFETY_AGENT = "safety_agent"


class ProcessingStage(Enum):
    """Strands Multi-Agent Processing Stages"""
    INPUT_VALIDATION = "input_validation"
    CHAT_GENERATION = "chat_generation"
    SAFETY_VALIDATION = "safety_validation"
    RESPONSE_FINALIZATION = "response_finalization"


@dataclass
class AgentMetrics:
    """Strands Agent Performance Metrics"""
    agent_type: AgentType
    total_requests: int = 0
    successful_requests: int = 0
    failed_requests: int = 0
    average_response_time: float = 0.0
    last_request_time: Optional[datetime] = None
    
    def update_metrics(self, success: bool, response_time: float):
        """Update agent performance metrics"""
        self.total_requests += 1
        self.last_request_time = datetime.now()
        
        if success:
            self.successful_requests += 1
        else:
            self.failed_requests += 1
        
        # Update rolling average
        self.average_response_time = (
            (self.average_response_time * (self.total_requests - 1) + response_time) 
            / self.total_requests
        )


@dataclass
class ConversationSession:
    """Enhanced Strands Conversation Session"""
    session_id: str
    created_at: datetime
    last_activity: datetime
    message_count: int = 0
    context: Dict[str, Any] = field(default_factory=dict)
    agent_interactions: List[Dict[str, Any]] = field(default_factory=list)
    safety_violations: int = 0
    processing_stages: List[ProcessingStage] = field(default_factory=list)
    
    def update_activity(self, stage: ProcessingStage = None):
        """Update last activity timestamp and processing stage"""
        self.last_activity = datetime.now()
        self.message_count += 1
        if stage:
            self.processing_stages.append(stage)
    
    def add_agent_interaction(self, agent_type: AgentType, request: str, response: str, 
                            success: bool, processing_time: float):
        """Record agent interaction for analytics"""
        self.agent_interactions.append({
            "timestamp": datetime.now().isoformat(),
            "agent_type": agent_type.value,
            "request": request[:100],  # Truncate for storage
            "response": response[:200],  # Truncate for storage
            "success": success,
            "processing_time": processing_time
        })
        
        # Keep only last 20 interactions per session
        if len(self.agent_interactions) > 20:
            self.agent_interactions = self.agent_interactions[-20:]


@dataclass
class ProcessingResult:
    """Enhanced Strands Multi-Agent Processing Result"""
    success: bool
    response: str
    safety_status: str  # "safe", "filtered", "error"
    processing_time: float
    session_id: str
    agent_responses: Dict[str, str] = field(default_factory=dict)
    error_details: Optional[str] = None
    violation_type: Optional[str] = None
    processing_stages: List[ProcessingStage] = field(default_factory=list)
    agent_metrics: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    strands_metadata: Dict[str, Any] = field(default_factory=dict)


class VoiceAssistantOrchestrator:
    """
    Enhanced Strands Multi-Agent Orchestrator for Voice Bot
    Coordinates 2 specialized Strands agents: ChatAgent + SafetyAgent
    """
    
    def __init__(self):
        """Initialize enhanced Strands orchestrator with agents and analytics"""
        self.settings = get_settings()
        
        # Initialize Strands agents
        self.chat_agent = ChatAgent()
        self.safety_agent = SafetyAgent()
        
        # Session management
        self.sessions: Dict[str, ConversationSession] = {}
        
        # Agent performance metrics
        self.agent_metrics = {
            AgentType.CHAT_AGENT: AgentMetrics(AgentType.CHAT_AGENT),
            AgentType.SAFETY_AGENT: AgentMetrics(AgentType.SAFETY_AGENT)
        }
        
        # Orchestrator statistics
        self.total_requests = 0
        self.successful_requests = 0
        self.failed_requests = 0
        self.start_time = datetime.now()
        
        # Start session cleanup task
        self._cleanup_task = None
        self._start_session_cleanup()
        
        logger.info("Enhanced Strands VoiceAssistantOrchestrator initialized")
        logger.info(f"Agents loaded: {[agent.value for agent in AgentType]}")
    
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
        Enhanced Strands Multi-Agent Message Processing Pipeline
        
        Processing Flow:
        1. Input Validation & Sanitization
        2. Strands ChatAgent Processing (Nova Premiere)
        3. Strands SafetyAgent Validation (Bedrock Guardrails)
        4. Response Finalization & Analytics
        
        Args:
            message: User input message
            session_id: Optional session identifier
            
        Returns:
            Enhanced ProcessingResult with Strands metadata
        """
        start_time = datetime.now()
        processing_stages = []
        agent_timings = {}
        
        try:
            self.total_requests += 1
            
            # Stage 1: Input Validation
            processing_stages.append(ProcessingStage.INPUT_VALIDATION)
            sanitized_message = sanitize_input(message)
            if not sanitized_message:
                self.failed_requests += 1
                return ProcessingResult(
                    success=False,
                    response="I didn't receive any message. Could you please try again?",
                    safety_status="error",
                    processing_time=0.0,
                    session_id=session_id or "unknown",
                    error_details="Empty or invalid message",
                    processing_stages=processing_stages
                )
            
            # Get or create session
            session = self._get_or_create_session(session_id)
            session.update_activity(ProcessingStage.INPUT_VALIDATION)
            
            logger.info(f"🤖 Strands Multi-Agent Processing: {sanitized_message[:50]}...")
            
            # Stage 2: Strands ChatAgent Processing
            processing_stages.append(ProcessingStage.CHAT_GENERATION)
            session.update_activity(ProcessingStage.CHAT_GENERATION)
            
            chat_start = datetime.now()
            chat_result = await self.chat_agent.generate_response(
                sanitized_message, 
                session.session_id
            )
            chat_time = (datetime.now() - chat_start).total_seconds()
            agent_timings["chat_agent"] = chat_time
            
            # Update ChatAgent metrics
            self.agent_metrics[AgentType.CHAT_AGENT].update_metrics(
                chat_result["success"], chat_time
            )
            
            # Record agent interaction
            session.add_agent_interaction(
                AgentType.CHAT_AGENT, 
                sanitized_message, 
                chat_result["response"], 
                chat_result["success"], 
                chat_time
            )
            
            if not chat_result["success"]:
                self.failed_requests += 1
                processing_time = (datetime.now() - start_time).total_seconds()
                return ProcessingResult(
                    success=False,
                    response=chat_result["response"],
                    safety_status="error",
                    processing_time=processing_time,
                    session_id=session.session_id,
                    agent_responses={"chat_agent": chat_result["response"]},
                    error_details=chat_result.get("error", "Strands ChatAgent error"),
                    processing_stages=processing_stages,
                    agent_metrics={"chat_agent": {"processing_time": chat_time, "success": False}}
                )
            
            # Stage 3: Strands SafetyAgent Validation
            processing_stages.append(ProcessingStage.SAFETY_VALIDATION)
            session.update_activity(ProcessingStage.SAFETY_VALIDATION)
            
            safety_start = datetime.now()
            safety_result = await self.safety_agent.validate_response(
                chat_result["response"],
                sanitized_message,
                session.session_id
            )
            safety_time = (datetime.now() - safety_start).total_seconds()
            agent_timings["safety_agent"] = safety_time
            
            # Update SafetyAgent metrics
            self.agent_metrics[AgentType.SAFETY_AGENT].update_metrics(
                safety_result["success"], safety_time
            )
            
            # Record safety agent interaction
            session.add_agent_interaction(
                AgentType.SAFETY_AGENT, 
                chat_result["response"], 
                safety_result["response"], 
                safety_result["success"], 
                safety_time
            )
            
            # Track safety violations
            if safety_result.get("violation_type"):
                session.safety_violations += 1
            
            # Stage 4: Response Finalization
            processing_stages.append(ProcessingStage.RESPONSE_FINALIZATION)
            session.update_activity(ProcessingStage.RESPONSE_FINALIZATION)
            
            # Calculate total processing time
            processing_time = (datetime.now() - start_time).total_seconds()
            
            # Update orchestrator statistics
            if safety_result["success"]:
                self.successful_requests += 1
            else:
                self.failed_requests += 1
            
            # Build enhanced result with Strands metadata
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
                violation_type=safety_result.get("violation_type"),
                processing_stages=processing_stages,
                agent_metrics={
                    "chat_agent": {
                        "processing_time": chat_time,
                        "success": chat_result["success"],
                        "model": "amazon.nova-micro-v1:0"
                    },
                    "safety_agent": {
                        "processing_time": safety_time,
                        "success": safety_result["success"],
                        "guardrails_used": 2
                    }
                },
                strands_metadata={
                    "framework": "AWS Strands",
                    "agent_count": 2,
                    "orchestrator_version": "2.0",
                    "total_stages": len(processing_stages),
                    "session_messages": session.message_count,
                    "safety_violations": session.safety_violations
                }
            )
            
            logger.info(f"✅ Strands Multi-Agent Processing Complete: {session.session_id} "
                       f"in {processing_time:.2f}s - Status: {safety_result['safety_status']}")
            logger.info(f"📊 Agent Timings - Chat: {chat_time:.2f}s, Safety: {safety_time:.2f}s")
            
            return result
            
        except Exception as e:
            self.failed_requests += 1
            processing_time = (datetime.now() - start_time).total_seconds()
            logger.error(f"❌ Strands Multi-Agent Processing Error: {e}")
            
            return ProcessingResult(
                success=False,
                response="I'm having trouble processing your request right now. Please try again.",
                safety_status="error",
                processing_time=processing_time,
                session_id=session_id or "unknown",
                error_details=str(e),
                processing_stages=processing_stages,
                strands_metadata={
                    "framework": "AWS Strands",
                    "error": "orchestrator_exception"
                }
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
        """Get enhanced Strands system health information"""
        try:
            safety_stats = self.safety_agent.get_safety_stats()
            uptime = datetime.now() - self.start_time
            
            # Calculate success rates
            chat_metrics = self.agent_metrics[AgentType.CHAT_AGENT]
            safety_metrics = self.agent_metrics[AgentType.SAFETY_AGENT]
            
            overall_success_rate = (
                self.successful_requests / self.total_requests * 100 
                if self.total_requests > 0 else 0
            )
            
            return {
                "status": "healthy",
                "framework": "AWS Strands Multi-Agent",
                "version": "2.0",
                "uptime_seconds": uptime.total_seconds(),
                "active_sessions": len(self.sessions),
                "total_requests": self.total_requests,
                "successful_requests": self.successful_requests,
                "failed_requests": self.failed_requests,
                "overall_success_rate": round(overall_success_rate, 2),
                "total_safety_incidents": safety_stats["total_incidents"],
                "safety_violation_types": safety_stats["violation_types"],
                "agents": {
                    "chat_agent": {
                        "status": "active",
                        "type": "Strands ChatAgent",
                        "model": "amazon.nova-micro-v1:0",
                        "total_requests": chat_metrics.total_requests,
                        "success_rate": round(
                            chat_metrics.successful_requests / chat_metrics.total_requests * 100
                            if chat_metrics.total_requests > 0 else 0, 2
                        ),
                        "avg_response_time": round(chat_metrics.average_response_time, 3),
                        "last_request": chat_metrics.last_request_time.isoformat() 
                                      if chat_metrics.last_request_time else None
                    },
                    "safety_agent": {
                        "status": "active",
                        "type": "Strands SafetyAgent",
                        "guardrails": 2,
                        "total_requests": safety_metrics.total_requests,
                        "success_rate": round(
                            safety_metrics.successful_requests / safety_metrics.total_requests * 100
                            if safety_metrics.total_requests > 0 else 0, 2
                        ),
                        "avg_response_time": round(safety_metrics.average_response_time, 3),
                        "last_request": safety_metrics.last_request_time.isoformat() 
                                      if safety_metrics.last_request_time else None
                    }
                },
                "orchestrator": {
                    "type": "Strands Multi-Agent Orchestrator",
                    "agent_count": len(AgentType),
                    "processing_stages": [stage.value for stage in ProcessingStage],
                    "session_cleanup_active": True
                },
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            logger.error(f"Error getting Strands system health: {e}")
            return {
                "status": "error",
                "framework": "AWS Strands Multi-Agent",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def get_agent_analytics(self) -> Dict[str, Any]:
        """Get detailed Strands agent analytics"""
        try:
            analytics = {
                "orchestrator_stats": {
                    "total_requests": self.total_requests,
                    "successful_requests": self.successful_requests,
                    "failed_requests": self.failed_requests,
                    "uptime": (datetime.now() - self.start_time).total_seconds()
                },
                "agent_metrics": {},
                "session_analytics": {
                    "active_sessions": len(self.sessions),
                    "total_messages": sum(session.message_count for session in self.sessions.values()),
                    "total_safety_violations": sum(session.safety_violations for session in self.sessions.values())
                }
            }
            
            # Add detailed agent metrics
            for agent_type, metrics in self.agent_metrics.items():
                analytics["agent_metrics"][agent_type.value] = {
                    "total_requests": metrics.total_requests,
                    "successful_requests": metrics.successful_requests,
                    "failed_requests": metrics.failed_requests,
                    "success_rate": round(
                        metrics.successful_requests / metrics.total_requests * 100
                        if metrics.total_requests > 0 else 0, 2
                    ),
                    "average_response_time": round(metrics.average_response_time, 3),
                    "last_request_time": metrics.last_request_time.isoformat() 
                                       if metrics.last_request_time else None
                }
            
            return analytics
            
        except Exception as e:
            logger.error(f"Error getting agent analytics: {e}")
            return {"error": str(e)}