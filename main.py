#!/usr/bin/env python3
"""
Main entry point for Alexa Voice Assistant
"""

import os
import sys
import logging
from pathlib import Path

# Add the current directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

from config import get_settings
from utils import setup_logging

def main():
    """Main application entry point"""
    
    # Load settings
    settings = get_settings()
    
    # Setup logging
    logger = setup_logging(settings.log_level)
    
    # Log startup information
    logger.info("=" * 50)
    logger.info("Starting Alexa Voice Assistant")
    logger.info("=" * 50)
    logger.info(f"Debug mode: {settings.debug}")
    logger.info(f"Log level: {settings.log_level}")
    logger.info(f"AWS Region: {settings.aws_region}")
    logger.info(f"Nova Model: {settings.nova_model_id}")
    logger.info(f"Session timeout: {settings.session_timeout}s")
    
    # Check AWS credentials
    if not settings.aws_access_key_id or not settings.aws_secret_access_key:
        logger.warning("AWS credentials not found in environment variables")
        logger.warning("Make sure to set AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY")
    
    try:
        # Import and run the FastAPI app
        import uvicorn
        from app import app
        
        logger.info("Starting FastAPI server...")
        
        # Run the server
        uvicorn.run(
            "app:app",
            host="0.0.0.0",
            port=8000,
            reload=settings.debug,
            log_level=settings.log_level.lower(),
            access_log=True
        )
        
    except KeyboardInterrupt:
        logger.info("Received shutdown signal")
    except Exception as e:
        logger.error(f"Failed to start application: {e}", exc_info=True)
        sys.exit(1)
    finally:
        logger.info("Alexa Voice Assistant stopped")


if __name__ == "__main__":
    main()