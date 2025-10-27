"""
Conversation management utilities
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class ConversationMetrics:
    """Conversation metrics for monitoring"""
    total_messages: int
    user_messages: int
    assistant_messages: int
    average_response_time: float
    safety_incidents: int
    session_duration: timedelta
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "total_messages": self.total_messages,
            "user_messages": self.user_messages,
            "assistant_messages": self.assistant_messages,
            "average_response_time": self.average_response_time,
            "safety_incidents": self.safety_incidents,
            "session_duration_seconds": self.session_duration.total_seconds()
        }


class ConversationAnalyzer:
    """Analyze conversation patterns and quality"""
    
    @staticmethod
    def analyze_conversation_flow(messages: List[Dict[str, str]]) -> Dict[str, Any]:
        """Analyze conversation flow and patterns"""
        if not messages:
            return {"status": "empty", "analysis": {}}
        
        user_messages = [msg for msg in messages if msg.get("role") == "user"]
        assistant_messages = [msg for msg in messages if msg.get("role") == "assistant"]
        
        # Calculate basic metrics
        total_messages = len(messages)
        user_count = len(user_messages)
        assistant_count = len(assistant_messages)
        
        # Analyze message lengths
        user_lengths = [len(msg.get("content", "")) for msg in user_messages]
        assistant_lengths = [len(msg.get("content", "")) for msg in assistant_messages]
        
        avg_user_length = sum(user_lengths) / len(user_lengths) if user_lengths else 0
        avg_assistant_length = sum(assistant_lengths) / len(assistant_lengths) if assistant_lengths else 0
        
        # Detect conversation patterns
        patterns = ConversationAnalyzer._detect_patterns(messages)
        
        return {
            "status": "analyzed",
            "analysis": {
                "total_messages": total_messages,
                "user_messages": user_count,
                "assistant_messages": assistant_count,
                "avg_user_message_length": avg_user_length,
                "avg_assistant_message_length": avg_assistant_length,
                "conversation_balance": user_count / max(assistant_count, 1),
                "patterns": patterns
            }
        }
    
    @staticmethod
    def _detect_patterns(messages: List[Dict[str, str]]) -> Dict[str, Any]:
        """Detect conversation patterns"""
        patterns = {
            "repetitive_questions": False,
            "short_responses": False,
            "engagement_level": "medium"
        }
        
        if len(messages) < 4:
            return patterns
        
        # Check for repetitive questions
        user_messages = [msg.get("content", "").lower() for msg in messages if msg.get("role") == "user"]
        if len(set(user_messages)) < len(user_messages) * 0.7:
            patterns["repetitive_questions"] = True
        
        # Check for short responses
        assistant_messages = [msg.get("content", "") for msg in messages if msg.get("role") == "assistant"]
        short_responses = sum(1 for msg in assistant_messages if len(msg) < 50)
        if short_responses > len(assistant_messages) * 0.5:
            patterns["short_responses"] = True
        
        # Determine engagement level
        if len(messages) > 10:
            patterns["engagement_level"] = "high"
        elif len(messages) < 4:
            patterns["engagement_level"] = "low"
        
        return patterns


class ConversationManager:
    """Enhanced conversation management"""
    
    def __init__(self):
        self.conversation_cache = {}
        self.metrics_cache = {}
    
    def get_conversation_summary(self, session_id: str, messages: List[Dict[str, str]]) -> Dict[str, Any]:
        """Generate conversation summary"""
        if not messages:
            return {"summary": "No conversation yet", "key_topics": [], "sentiment": "neutral"}
        
        # Extract key information
        user_messages = [msg.get("content", "") for msg in messages if msg.get("role") == "user"]
        assistant_messages = [msg.get("content", "") for msg in messages if msg.get("role") == "assistant"]
        
        # Simple topic extraction (in a real implementation, you'd use NLP)
        topics = self._extract_topics(user_messages)
        
        # Generate summary
        summary = f"Conversation with {len(user_messages)} user messages and {len(assistant_messages)} responses."
        if topics:
            summary += f" Main topics: {', '.join(topics[:3])}."
        
        return {
            "summary": summary,
            "key_topics": topics,
            "sentiment": "positive",  # Simplified sentiment
            "message_count": len(messages),
            "last_activity": messages[-1].get("timestamp") if messages else None
        }
    
    def _extract_topics(self, messages: List[str]) -> List[str]:
        """Simple topic extraction from messages"""
        # This is a simplified implementation
        # In production, you'd use proper NLP libraries
        
        common_words = set(['the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them', 'my', 'your', 'his', 'her', 'its', 'our', 'their'])
        
        word_freq = {}
        for message in messages:
            words = message.lower().split()
            for word in words:
                word = word.strip('.,!?";')
                if len(word) > 3 and word not in common_words:
                    word_freq[word] = word_freq.get(word, 0) + 1
        
        # Return top topics
        topics = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        return [topic[0] for topic in topics[:5]]
    
    def calculate_metrics(self, session_id: str, messages: List[Dict[str, str]], 
                         response_times: List[float], safety_incidents: int,
                         session_start: datetime) -> ConversationMetrics:
        """Calculate conversation metrics"""
        
        user_count = sum(1 for msg in messages if msg.get("role") == "user")
        assistant_count = sum(1 for msg in messages if msg.get("role") == "assistant")
        
        avg_response_time = sum(response_times) / len(response_times) if response_times else 0
        session_duration = datetime.now() - session_start
        
        metrics = ConversationMetrics(
            total_messages=len(messages),
            user_messages=user_count,
            assistant_messages=assistant_count,
            average_response_time=avg_response_time,
            safety_incidents=safety_incidents,
            session_duration=session_duration
        )
        
        self.metrics_cache[session_id] = metrics
        return metrics
    
    def get_conversation_health(self, session_id: str) -> Dict[str, Any]:
        """Get conversation health indicators"""
        metrics = self.metrics_cache.get(session_id)
        if not metrics:
            return {"status": "unknown", "health_score": 0}
        
        # Calculate health score (0-100)
        health_score = 100
        
        # Penalize for safety incidents
        if metrics.safety_incidents > 0:
            health_score -= min(metrics.safety_incidents * 20, 60)
        
        # Penalize for very slow responses
        if metrics.average_response_time > 5.0:
            health_score -= 20
        
        # Bonus for engagement
        if metrics.total_messages > 5:
            health_score += 10
        
        health_score = max(0, min(100, health_score))
        
        status = "excellent" if health_score >= 80 else "good" if health_score >= 60 else "fair" if health_score >= 40 else "poor"
        
        return {
            "status": status,
            "health_score": health_score,
            "metrics": metrics.to_dict(),
            "recommendations": self._get_health_recommendations(metrics)
        }
    
    def _get_health_recommendations(self, metrics: ConversationMetrics) -> List[str]:
        """Get recommendations for improving conversation health"""
        recommendations = []
        
        if metrics.safety_incidents > 0:
            recommendations.append("Review conversation topics to avoid safety issues")
        
        if metrics.average_response_time > 3.0:
            recommendations.append("Consider optimizing response generation for better performance")
        
        if metrics.total_messages < 3:
            recommendations.append("Encourage more interaction to build conversation context")
        
        return recommendations