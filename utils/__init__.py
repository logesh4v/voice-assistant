"""
Utility functions for Alexa Voice Assistant
"""

import logging
import uuid
from datetime import datetime
from typing import Dict, Any


def setup_logging(log_level: str = "INFO") -> logging.Logger:
    """Setup application logging"""
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    return logging.getLogger(__name__)


def generate_session_id() -> str:
    """Generate a unique session ID"""
    return str(uuid.uuid4())


def get_timestamp() -> str:
    """Get current timestamp in ISO format"""
    return datetime.now().isoformat()


def sanitize_input(text: str) -> str:
    """Sanitize user input"""
    if not text:
        return ""
    
    # Remove potentially harmful characters
    sanitized = text.strip()
    # Limit length to prevent abuse
    if len(sanitized) > 1000:
        sanitized = sanitized[:1000]
    
    return sanitized