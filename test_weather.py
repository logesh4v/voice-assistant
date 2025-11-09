#!/usr/bin/env python3
"""
Test script for WeatherAgent functionality
"""

import sys
import asyncio
sys.path.append('.')

from agents.weather_agent import WeatherAgent

async def test_weather_agent():
    """Test the enhanced WeatherAgent"""
    try:
        agent = WeatherAgent()
        print('✅ WeatherAgent initialized successfully')
        print(f'🔑 Has weather API configured: {agent.has_weather_api}')
        print(f'🔑 API Key: {agent.openweather_api_key[:8] if agent.openweather_api_key else "None"}...')
        
        # Check if agent has tools attribute
        if hasattr(agent.agent, 'tools'):
            print(f'🛠️ Available tools: {len(agent.agent.tools)}')
            tool_names = [tool.name if hasattr(tool, 'name') else str(tool) for tool in agent.agent.tools]
            print(f'📋 Tools: {", ".join(tool_names)}')
        else:
            print('🛠️ Agent tools not accessible via .tools attribute')
        
        # Test a weather query
        print('\n🌤️ Testing weather query...')
        result = await agent.process_weather_query('What is the weather in Dindigul?', 'test_session')
        
        print(f'📊 Query successful: {result["success"]}')
        print(f'🤖 Agent: {result["agent"]}')
        print(f'⏱️ Processing time: {result["processing_time"]:.2f}s')
        
        if result["success"]:
            print(f'📝 Response length: {len(result["response"])} characters')
            print(f'🔍 Response preview: {result["response"][:200]}...')
        else:
            print(f'❌ Error: {result.get("error", "Unknown error")}')
            
    except Exception as e:
        print(f'❌ Test failed: {e}')
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_weather_agent())