#!/usr/bin/env python3
"""
Test ChatAgent directly to isolate conversation memory issues
"""

import sys
import asyncio
sys.path.append('.')

from agents.chat_agent import ChatAgent

async def test_chat_agent():
    """Test ChatAgent conversation memory"""
    try:
        agent = ChatAgent()
        print('✅ ChatAgent initialized successfully')
        
        # Test conversation memory
        session_id = "test_memory_session"
        
        # First message
        print('\n--- First Message ---')
        result1 = await agent.generate_response('Hello, my name is Alice', session_id)
        print(f'Response 1: {result1["response"]}')
        
        # Second message to test memory
        print('\n--- Second Message (Testing Memory) ---')
        result2 = await agent.generate_response('What is my name?', session_id)
        print(f'Response 2: {result2["response"]}')
        
        # Third message
        print('\n--- Third Message ---')
        result3 = await agent.generate_response('How are you today?', session_id)
        print(f'Response 3: {result3["response"]}')
        
        # Check conversation context
        print('\n--- Conversation Context ---')
        context = agent._get_conversation_context(session_id)
        print(f'Context length: {len(context)} messages')
        for i, msg in enumerate(context):
            print(f'{i+1}. {msg["role"]}: {msg["content"][:50]}...')
        
    except Exception as e:
        print(f'❌ Test failed: {e}')
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_chat_agent())