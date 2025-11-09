"""
API data models for FastAPI endpoints
"""

from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """Request model for chat endpoint"""
    message: str = Field(..., min_length=1, max_length=1000, description="User message")
    session_id: Optional[str] = Field(None, description="Session identifier")
    
    class Config:
        schema_extra = {
            "example": {
                "message": "Hello, how are you?",
                "session_id": "abc123"
            }
        }


class ChatResponse(BaseModel):
    """Response model for chat endpoint"""
    success: bool = Field(..., description="Whether the request was successful")
    response: str = Field(..., description="Assistant response")
    session_id: str = Field(..., description="Session identifier")
    safety_status: str = Field(..., description="Safety validation status")
    processing_time: float = Field(..., description="Processing time in seconds")
    violation_type: Optional[str] = Field(None, description="Type of safety violation if any")
    error_message: Optional[str] = Field(None, description="Error message if applicable")
    
    class Config:
        schema_extra = {
            "example": {
                "success": True,
                "response": "Hello! I'm doing great, thank you for asking. How can I help you today?",
                "session_id": "abc123",
                "safety_status": "safe",
                "processing_time": 1.23,
                "violation_type": None,
                "error_message": None
            }
        }


class ClearChatRequest(BaseModel):
    """Request model for clearing chat"""
    session_id: str = Field(..., description="Session identifier to clear")


class ClearChatResponse(BaseModel):
    """Response model for clearing chat"""
    success: bool = Field(..., description="Whether the operation was successful")
    message: str = Field(..., description="Operation result message")
    session_id: str = Field(..., description="Session identifier")


class SessionInfo(BaseModel):
    """Session information model"""
    exists: bool = Field(..., description="Whether the session exists")
    session_id: str = Field(..., description="Session identifier")
    created_at: Optional[str] = Field(None, description="Session creation timestamp")
    last_activity: Optional[str] = Field(None, description="Last activity timestamp")
    message_count: Optional[int] = Field(None, description="Number of messages in session")
    has_conversation_context: Optional[bool] = Field(None, description="Whether session has conversation context")


class AgentHealthInfo(BaseModel):
    """Individual agent health information"""
    status: str = Field(..., description="Agent status")
    type: str = Field(..., description="Agent type")
    specialization: str = Field(..., description="Agent specialization")
    total_requests: Optional[int] = Field(None, description="Total requests processed")
    success_rate: Optional[float] = Field(None, description="Success rate percentage")
    avg_response_time: Optional[float] = Field(None, description="Average response time")
    last_request: Optional[str] = Field(None, description="Last request timestamp")
    model: Optional[str] = Field(None, description="AI model used")
    guardrails: Optional[int] = Field(None, description="Number of guardrails (for safety agent)")


class OrchestratorInfo(BaseModel):
    """Orchestrator information"""
    type: str = Field(..., description="Orchestrator type")
    agent_count: int = Field(..., description="Number of agents")
    processing_stages: List[str] = Field(..., description="Processing stages")
    routing_enabled: Optional[bool] = Field(None, description="Whether routing is enabled")
    session_cleanup_active: bool = Field(..., description="Whether session cleanup is active")


class HealthResponse(BaseModel):
    """Enhanced health check response model"""
    status: str = Field(..., description="System status")
    framework: Optional[str] = Field(None, description="Framework name")
    version: Optional[str] = Field(None, description="System version")
    uptime_seconds: Optional[float] = Field(None, description="System uptime in seconds")
    active_sessions: Optional[int] = Field(None, description="Number of active sessions")
    total_requests: Optional[int] = Field(None, description="Total requests processed")
    successful_requests: Optional[int] = Field(None, description="Successful requests")
    failed_requests: Optional[int] = Field(None, description="Failed requests")
    overall_success_rate: Optional[float] = Field(None, description="Overall success rate percentage")
    total_safety_incidents: Optional[int] = Field(None, description="Total safety incidents")
    safety_violation_types: Optional[Dict[str, int]] = Field(None, description="Safety violation type counts")
    agents: Optional[Dict[str, AgentHealthInfo]] = Field(None, description="Agent health information")
    orchestrator: Optional[OrchestratorInfo] = Field(None, description="Orchestrator information")
    timestamp: str = Field(..., description="Health check timestamp")
    error: Optional[str] = Field(None, description="Error message if status is error")