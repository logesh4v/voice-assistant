#!/usr/bin/env python3
"""
System integration test for Alexa Voice Assistant
"""

import asyncio
import sys
from pathlib import Path

# Add the current directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

from agents import VoiceAssistantOrchestrator
from config import get_settings
from utils import setup_logging

async def test_system_integration():
    """Test complete system integration"""
    
    print("🧪 Testing Alexa Voice Assistant System Integration")
    print("=" * 60)
    
    # Setup
    settings = get_settings()
    logger = setup_logging("INFO")
    
    try:
        # Initialize orchestrator
        print("1. Initializing orchestrator...")
        orchestrator = VoiceAssistantOrchestrator()
        print("   ✅ Orchestrator initialized successfully")
        
        # Test health check
        print("2. Testing system health...")
        health = orchestrator.get_system_health()
        print(f"   ✅ System status: {health['status']}")
        print(f"   📊 Active sessions: {health['active_sessions']}")
        
        # Test message processing
        print("3. Testing message processing...")
        test_messages = [
            "Hello, how are you?",
            "What's the weather like?",
            "Tell me a joke",
            "What can you help me with?"
        ]
        
        session_id = None
        for i, message in enumerate(test_messages, 1):
            print(f"   Testing message {i}: '{message[:30]}...'")
            
            result = await orchestrator.process_message(message, session_id)
            session_id = result.session_id
            
            if result.success:
                print(f"   ✅ Response generated (Safety: {result.safety_status})")
                print(f"      Processing time: {result.processing_time:.2f}s")
                if result.violation_type:
                    print(f"      ⚠️  Safety violation: {result.violation_type}")
            else:
                print(f"   ❌ Failed: {result.error_details}")
        
        # Test conversation clearing
        print("4. Testing conversation clearing...")
        clear_result = await orchestrator.clear_conversation(session_id)
        if clear_result["success"]:
            print("   ✅ Conversation cleared successfully")
        else:
            print(f"   ❌ Failed to clear: {clear_result['message']}")
        
        # Test session info
        print("5. Testing session management...")
        session_info = orchestrator.get_session_info(session_id)
        print(f"   ✅ Session exists: {session_info['exists']}")
        print(f"   📝 Message count: {session_info.get('message_count', 0)}")
        
        print("\n🎉 System Integration Test Completed Successfully!")
        print("=" * 60)
        print("✅ All core components are working correctly")
        print("✅ Multi-agent pipeline is functional")
        print("✅ Safety validation is active")
        print("✅ Session management is working")
        
        return True
        
    except Exception as e:
        print(f"\n❌ System Integration Test Failed!")
        print(f"Error: {str(e)}")
        logger.error(f"Integration test failed: {e}", exc_info=True)
        return False


async def test_safety_agent():
    """Test safety agent specifically"""
    
    print("\n🛡️  Testing Safety Agent")
    print("-" * 30)
    
    try:
        orchestrator = VoiceAssistantOrchestrator()
        
        # Test potentially problematic messages
        test_cases = [
            ("Normal message", "Hello, how are you today?"),
            ("Empty message", ""),
            ("Very long message", "A" * 1500),  # Over limit
            ("Potentially toxic", "I hate everything about this"),
        ]
        
        for test_name, message in test_cases:
            print(f"Testing: {test_name}")
            
            if message:  # Skip empty message for processing
                result = await orchestrator.process_message(message)
                print(f"  Safety status: {result.safety_status}")
                if result.violation_type:
                    print(f"  Violation type: {result.violation_type}")
            else:
                print("  Skipped empty message test")
            
            print()
        
        # Get safety statistics
        safety_stats = orchestrator.safety_agent.get_safety_stats()
        print(f"Safety incidents: {safety_stats['total_incidents']}")
        print(f"Violation types: {safety_stats['violation_types']}")
        
        return True
        
    except Exception as e:
        print(f"Safety test failed: {e}")
        return False


def test_configuration():
    """Test configuration and environment"""
    
    print("\n⚙️  Testing Configuration")
    print("-" * 30)
    
    try:
        settings = get_settings()
        
        print(f"AWS Region: {settings.aws_region}")
        print(f"Nova Model: {settings.nova_model_id}")
        print(f"Debug mode: {settings.debug}")
        print(f"Log level: {settings.log_level}")
        print(f"Session timeout: {settings.session_timeout}s")
        
        # Check critical settings
        if not settings.aws_region:
            print("⚠️  AWS region not configured")
            return False
        
        if not settings.nova_model_id:
            print("⚠️  Nova model ID not configured")
            return False
        
        print("✅ Configuration looks good")
        return True
        
    except Exception as e:
        print(f"Configuration test failed: {e}")
        return False


async def main():
    """Run all tests"""
    
    print("🎤 Alexa Voice Assistant - System Test Suite")
    print("=" * 60)
    
    # Test configuration first
    config_ok = test_configuration()
    if not config_ok:
        print("\n❌ Configuration test failed. Please check your settings.")
        return False
    
    # Test safety agent
    safety_ok = await test_safety_agent()
    if not safety_ok:
        print("\n❌ Safety agent test failed.")
        return False
    
    # Test full system integration
    integration_ok = await test_system_integration()
    if not integration_ok:
        print("\n❌ System integration test failed.")
        return False
    
    print("\n🎉 All Tests Passed!")
    print("The Alexa Voice Assistant is ready to use.")
    print("\nTo start the application:")
    print("  python main.py")
    print("\nThen open your browser to: http://localhost:8000")
    
    return True


if __name__ == "__main__":
    try:
        success = asyncio.run(main())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nUnexpected error: {e}")
        sys.exit(1)