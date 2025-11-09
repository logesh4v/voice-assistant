#!/usr/bin/env python3
"""
Test full weather system with orchestrator
"""

import asyncio
import sys
sys.path.append('.')

from agents.orchestrator import VoiceAssistantOrchestrator

async def test_weather_system():
    """Test the full weather system"""
    try:
        print("🚀 Initializing Voice Assistant Orchestrator...")
        orchestrator = VoiceAssistantOrchestrator()
        
        print("🌤️ Testing weather query...")
        result = await orchestrator.process_message(
            'What is the current weather in Dindigul?', 
            'test_session'
        )
        
        print(f"📊 Success: {result.success}")
        print(f"🛡️ Safety Status: {result.safety_status}")
        print(f"⏱️ Processing Time: {result.processing_time:.2f}s")
        print(f"📝 Response Length: {len(result.response)} characters")
        print(f"🤖 Agent Responses: {list(result.agent_responses.keys())}")
        print("\n🔍 Full Response:")
        print("=" * 50)
        print(result.response)
        print("=" * 50)
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_weather_system())