"""
FastAPI backend service for Alexa Voice Assistant
"""

import logging
from typing import Optional
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware

from models.api_models import (
    ChatRequest, ChatResponse, ClearChatRequest, ClearChatResponse,
    SessionInfo, HealthResponse
)
from agents import VoiceAssistantOrchestrator
from config import get_settings
from utils import setup_logging

# Initialize settings and logging
settings = get_settings()
logger = setup_logging(settings.log_level)

# Create FastAPI application
app = FastAPI(
    title="Alexa Voice Assistant",
    description="AI voice assistant with multi-agent orchestration",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Initialize orchestrator
orchestrator = VoiceAssistantOrchestrator()

logger.info("FastAPI application initialized")


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Serve main chat interface"""
    try:
        return templates.TemplateResponse("index.html", {"request": request})
    except Exception as e:
        logger.error(f"Error serving home page: {e}")
        raise HTTPException(status_code=500, detail="Error loading page")


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Process chat message through multi-agent pipeline
    
    Args:
        request: Chat request with message and optional session_id
        
    Returns:
        Chat response with assistant message and metadata
    """
    try:
        logger.info(f"Received chat request: {request.message[:50]}...")
        
        # Process message through orchestrator
        result = await orchestrator.process_message(
            message=request.message,
            session_id=request.session_id
        )
        
        # Build response
        response = ChatResponse(
            success=result.success,
            response=result.response,
            session_id=result.session_id,
            safety_status=result.safety_status,
            processing_time=result.processing_time,
            violation_type=result.violation_type,
            error_message=result.error_details if not result.success else None
        )
        
        logger.info(f"Chat response sent for session {result.session_id}")
        return response
        
    except Exception as e:
        logger.error(f"Error in chat endpoint: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing message: {str(e)}")


@app.post("/api/clear", response_model=ClearChatResponse)
async def clear_chat(request: ClearChatRequest):
    """
    Clear conversation history for session
    
    Args:
        request: Clear chat request with session_id
        
    Returns:
        Clear chat response with operation result
    """
    try:
        logger.info(f"Clearing chat for session {request.session_id}")
        
        result = await orchestrator.clear_conversation(request.session_id)
        
        response = ClearChatResponse(
            success=result["success"],
            message=result["message"],
            session_id=result["session_id"]
        )
        
        return response
        
    except Exception as e:
        logger.error(f"Error clearing chat: {e}")
        raise HTTPException(status_code=500, detail=f"Error clearing chat: {str(e)}")


@app.get("/api/session/{session_id}", response_model=SessionInfo)
async def get_session_info(session_id: str):
    """
    Get information about a session
    
    Args:
        session_id: Session identifier
        
    Returns:
        Session information
    """
    try:
        session_info = orchestrator.get_session_info(session_id)
        
        return SessionInfo(
            exists=session_info["exists"],
            session_id=session_info["session_id"],
            created_at=session_info.get("created_at"),
            last_activity=session_info.get("last_activity"),
            message_count=session_info.get("message_count"),
            has_conversation_context=session_info.get("has_conversation_context")
        )
        
    except Exception as e:
        logger.error(f"Error getting session info: {e}")
        raise HTTPException(status_code=500, detail=f"Error getting session info: {str(e)}")


@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    """
    System health check endpoint
    
    Returns:
        System health information
    """
    try:
        health_info = orchestrator.get_system_health()
        
        return HealthResponse(
            status=health_info["status"],
            active_sessions=health_info.get("active_sessions"),
            total_safety_incidents=health_info.get("total_safety_incidents"),
            safety_violation_types=health_info.get("safety_violation_types"),
            agents=health_info.get("agents"),
            timestamp=health_info["timestamp"],
            error=health_info.get("error")
        )
        
    except Exception as e:
        logger.error(f"Error in health check: {e}")
        return HealthResponse(
            status="error",
            timestamp="",
            error=str(e)
        )


@app.exception_handler(404)
async def not_found_handler(request: Request, exc: HTTPException):
    """Handle 404 errors"""
    return JSONResponse(
        status_code=404,
        content={"detail": "Endpoint not found"}
    )


@app.exception_handler(500)
async def internal_error_handler(request: Request, exc: HTTPException):
    """Handle 500 errors"""
    logger.error(f"Internal server error: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )


if __name__ == "__main__":
    import uvicorn
    
    logger.info("Starting Alexa Voice Assistant server...")
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )