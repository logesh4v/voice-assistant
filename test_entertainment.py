#!/usr/bin/env python3
"""
Test EntertainmentAgent functionality
"""

import sys
import asyncio
sys.path.append('.')

from agents.entertainment_agent import EntertainmentAgent

async def test_entertainment_agent():
    """Test the EntertainmentAgent"""
    try:
        agent = EntertainmentAgent()
        print('✅ EntertainmentAgent initialized successfully')
        
        # Test a movie query
        result = await agent.process_entertainment_query('Tell me some romantic Tamil movies', 'test_session')
        
        print(f'📊 Query successful: {result["success"]}')
        print(f'🤖 Agent: {result["agent"]}')
        print(f'⏱️ Processing time: {result["processing_time"]:.2f}s')
        print(f'📝 Response length: {len(result["response"])} characters')
        print('\n🔍 Full Response:')
        print('=' * 50)
        print(result["response"])
        print('=' * 50)
        
    except Exception as e:
        print(f'❌ Test failed: {e}')
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_entertainment_agent())