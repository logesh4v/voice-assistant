"""
Error handling utilities for Alexa Voice Assistant
"""

import logging
from typing import Dict, Any, Optional
from enum import Enum

logger = logging.getLogger(__name__)


class ErrorType(Enum):
    """Error type enumeration"""
    SPEECH_RECOGNITION = "speech_recognition"
    MODEL_UNAVAILABLE = "model_unavailable"
    SAFETY_VIOLATION = "safety_violation"
    NETWORK_ERROR = "network_error"
    VALIDATION_ERROR = "validation_error"
    SYSTEM_ERROR = "system_error"


class ErrorHandler:
    """Centralized error handling for the voice assistant"""
    
    @staticmethod
    def handle_speech_error(error_code: str = None) -> str:
        """Handle speech recognition errors"""
        error_messages = {
            "no-speech": "I couldn't hear you clearly. Please try speaking again or type your message.",
            "audio-capture": "I can't access your microphone. Please check your browser settings and try again.",
            "not-allowed": "Microphone permission is required. Please allow microphone access and try again.",
            "network": "There's a network issue. Please check your connection and try again.",
            "aborted": "Speech recognition was interrupted. Please try again.",
            "language-not-supported": "Your language isn't supported. Please try typing your message instead."
        }
        
        message = error_messages.get(error_code, "Speech recognition failed. Please try typing your message.")
        logger.warning(f"Speech recognition error: {error_code} - {message}")
        return message
    
    @staticmethod
    def handle_model_error(error_details: str = None) -> str:
        """Handle model unavailability errors"""
        message = "I'm having trouble thinking right now. Please try again in a moment."
        logger.error(f"Model error: {error_details}")
        return message
    
    @staticmethod
    def handle_safety_violation(violation_type: str, details: str = None) -> str:
        """Handle safety violation errors"""
        fallback_messages = {
            "toxicity": "I'm sorry, I can't provide that type of information. Let's try a different topic.",
            "relevance": "I'm not sure about that. Could you ask me something else?",
            "grounding": "I don't have reliable information about that right now. Is there something else I can help with?",
            "inappropriate": "I'd prefer to keep our conversation appropriate. How else can I assist you?",
            "hallucination": "I want to make sure I give you accurate information. Let me try a different approach to your question."
        }
        
        message = fallback_messages.get(violation_type, "I'm sorry, I can't provide that information right now. How else can I assist you?")
        logger.warning(f"Safety violation: {violation_type} - {details}")
        return message
    
    @staticmethod
    def handle_network_error(status_code: int = None, details: str = None) -> str:
        """Handle network and API errors"""
        if status_code:
            if status_code == 429:
                message = "I'm receiving too many requests right now. Please wait a moment and try again."
            elif status_code >= 500:
                message = "There's a server issue. Please try again in a few moments."
            elif status_code == 401:
                message = "There's an authentication issue. Please refresh the page and try again."
            else:
                message = "There's a connection issue. Please check your internet and try again."
        else:
            message = "I'm having trouble connecting. Please check your internet connection and try again."
        
        logger.error(f"Network error: {status_code} - {details}")
        return message
    
    @staticmethod
    def handle_validation_error(field: str, issue: str) -> str:
        """Handle input validation errors"""
        message = f"There's an issue with your {field}: {issue}. Please try again."
        logger.warning(f"Validation error: {field} - {issue}")
        return message
    
    @staticmethod
    def handle_system_error(error: Exception, context: str = None) -> str:
        """Handle general system errors"""
        message = "Something went wrong on my end. Please try again, and if the problem persists, please refresh the page."
        logger.error(f"System error in {context}: {str(error)}", exc_info=True)
        return message
    
    @staticmethod
    def create_error_response(
        error_type: ErrorType,
        message: str,
        details: Optional[str] = None,
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Create standardized error response"""
        return {
            "success": False,
            "error_type": error_type.value,
            "message": message,
            "details": details,
            "session_id": session_id,
            "timestamp": logger.handlers[0].formatter.formatTime(logger.makeRecord(
                logger.name, logging.ERROR, "", 0, "", (), None
            )) if logger.handlers else None
        }
    
    @staticmethod
    def log_error_metrics(error_type: ErrorType, details: Dict[str, Any]):
        """Log error metrics for monitoring"""
        logger.info(f"Error metrics - Type: {error_type.value}, Details: {details}")


class RetryHandler:
    """Handle retry logic for failed operations"""
    
    @staticmethod
    def should_retry(error_type: ErrorType, attempt: int, max_attempts: int = 3) -> bool:
        """Determine if operation should be retried"""
        if attempt >= max_attempts:
            return False
        
        # Don't retry validation errors or safety violations
        if error_type in [ErrorType.VALIDATION_ERROR, ErrorType.SAFETY_VIOLATION]:
            return False
        
        # Retry network and system errors
        return error_type in [ErrorType.NETWORK_ERROR, ErrorType.SYSTEM_ERROR, ErrorType.MODEL_UNAVAILABLE]
    
    @staticmethod
    def get_retry_delay(attempt: int) -> float:
        """Get exponential backoff delay"""
        return min(2 ** attempt, 10)  # Max 10 seconds