"""
KnowledgeAgent - Specialized agent for factual information and knowledge queries
"""

import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
from strands import Agent
from strands.models import BedrockModel
from config import get_settings

logger = logging.getLogger(__name__)

# Knowledge agent system prompt
KNOWLEDGE_AGENT_SYSTEM_PROMPT = """You are a specialized knowledge assistant with expertise in providing accurate, factual information. Your role is to answer questions about:

- General knowledge and facts
- Science, technology, and research
- History, geography, and culture
- Current events and news (within your knowledge cutoff)
- Educational topics and explanations
- Reference information and definitions

Guidelines:
- Provide accurate, well-sourced information
- Cite sources when possible and relevant
- Admit when you don't know something rather than guessing
- Offer to clarify or provide more detail when helpful
- Use clear, educational language appropriate for the user
- Structure complex information in an organized way
- Distinguish between facts and opinions
- Provide context when it helps understanding

Response format:
- Keep responses informative but concise (under 200 words for voice)
- Use bullet points or numbered lists for complex information
- Provide follow-up suggestions when relevant
- Include confidence level for uncertain information

Remember: You are the knowledge specialist in a multi-agent system. Focus on factual accuracy and educational value."""


class KnowledgeAgent:
    """
    Strands KnowledgeAgent for factual information and educational content
    """
    
    def __init__(self):
        """Initialize KnowledgeAgent with Nova Premiere model"""
        self.settings = get_settings()
        self.model = self._create_model()
        self.agent = self._create_agent()
        self.query_history = {}  # Store query patterns for optimization
        
    def _create_model(self) -> BedrockModel:
        """Create and configure Nova Premiere model for knowledge queries"""
        try:
            model = BedrockModel(
                model_id=self.settings.nova_model_id,
                region=self.settings.aws_region,
                temperature=0.3,  # Lower temperature for factual accuracy
                max_tokens=self.settings.model_max_tokens,
                top_p=0.8,  # More focused responses
                streaming=False
            )
            logger.info(f"Created KnowledgeAgent Nova model: {self.settings.nova_model_id}")
            return model
        except Exception as e:
            logger.error(f"Failed to create KnowledgeAgent model: {e}")
            raise
    
    def _create_agent(self) -> Agent:
        """Create Strands agent for knowledge queries"""
        try:
            agent = Agent(
                model=self.model,
                system_prompt=KNOWLEDGE_AGENT_SYSTEM_PROMPT,
                name="KnowledgeAgent",
                description="Specialized agent for factual information and educational content"
            )
            logger.info("Created KnowledgeAgent successfully")
            return agent
        except Exception as e:
            logger.error(f"Failed to create KnowledgeAgent: {e}")
            raise
    
    async def process_knowledge_query(self, message: str, session_id: str) -> Dict[str, Any]:
        """
        Process knowledge query using specialized knowledge agent
        
        Args:
            message: User knowledge query
            session_id: Session identifier
            
        Returns:
            Knowledge response with metadata
        """
        try:
            start_time = datetime.now()
            
            logger.info(f"🧠 KnowledgeAgent processing query: {message[:50]}...")
            
            # Enhance query with knowledge context
            enhanced_query = f"""Knowledge Query: {message}

Please provide a comprehensive but concise answer focusing on factual accuracy. 
If this involves recent events beyond your knowledge cutoff, please mention that limitation.
Structure your response clearly for voice delivery."""
            
            # Generate knowledge response
            response = self.agent(enhanced_query)
            response_text = str(response).strip()
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            # Store query pattern for optimization
            self._store_query_pattern(message, session_id)
            
            logger.info(f"✅ KnowledgeAgent response generated in {processing_time:.2f}s")
            
            return {
                "success": True,
                "response": response_text,
                "agent": "KnowledgeAgent",
                "session_id": session_id,
                "processing_time": processing_time,
                "query_type": "knowledge",
                "model": self.settings.nova_model_id
            }
            
        except Exception as e:
            processing_time = (datetime.now() - start_time).total_seconds()
            logger.error(f"❌ KnowledgeAgent error: {e}")
            return {
                "success": False,
                "response": "I'm having trouble accessing knowledge information right now. Please try again.",
                "agent": "KnowledgeAgent",
                "session_id": session_id,
                "error": str(e),
                "processing_time": processing_time
            }
    
    def _store_query_pattern(self, message: str, session_id: str):
        """Store query patterns for optimization"""
        if session_id not in self.query_history:
            self.query_history[session_id] = []
        
        self.query_history[session_id].append({
            "query": message[:100],  # Truncate for storage
            "timestamp": datetime.now().isoformat(),
            "type": "knowledge"
        })
        
        # Keep only last 10 queries per session
        if len(self.query_history[session_id]) > 10:
            self.query_history[session_id] = self.query_history[session_id][-10:]
    
    def get_agent_stats(self) -> Dict[str, Any]:
        """Get KnowledgeAgent statistics"""
        total_queries = sum(len(queries) for queries in self.query_history.values())
        active_sessions = len(self.query_history)
        
        return {
            "agent_type": "KnowledgeAgent",
            "total_knowledge_queries": total_queries,
            "active_sessions": active_sessions,
            "specialization": "Factual information and educational content",
            "model_config": {
                "temperature": 0.3,
                "top_p": 0.8,
                "focus": "factual_accuracy"
            }
        }