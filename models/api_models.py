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


class HealthResponse(BaseModel):
    """Health check response model"""
    status: str = Field(..., description="System status")
    active_sessions: Optional[int] = Field(None, description="Number of active sessions")
    total_safety_incidents: Optional[int] = Field(None, description="Total safety incidents")
    safety_violation_types: Optional[Dict[str, int]] = Field(None, description="Safety violation type counts")
    agents: Optional[Dict[str, str]] = Field(None, description="Agent status")
    timestamp: str = Field(..., description="Health check timestamp")
    error: Optional[str] = Field(None, description="Error message if status is error")