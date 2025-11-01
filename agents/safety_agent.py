"""
SafetyAgent - Content validation using AWS Bedrock guardrails and custom validation
"""

import logging
from typing import Dict, Any, Optional
from datetime import datetime
import re
import boto3
from botocore.exceptions import ClientError
from config import get_settings

logger = logging.getLogger(__name__)

# Safety fallback responses for different violation types
SAFETY_FALLBACKS = {
    "toxicity": "I'm sorry, I can't provide that type of information. Let's try a different topic.",
    "relevance": "I'm not sure about that. Could you ask me something else?",
    "grounding": "I don't have reliable information about that right now. Is there something else I can help with?",
    "hallucination": "I want to make sure I give you accurate information. Let me try a different approach to your question.",
    "inappropriate": "I'd prefer to keep our conversation appropriate. How else can I assist you?",
    "bedrock_guardrail": "I can't provide that information as it doesn't meet our content guidelines. How else can I help you?",
    "topic_policy": "I can't discuss that topic. Is there something else I can help you with?",
    "content_policy": "I can't provide that type of content. Let's try a different approach.",
    "word_policy": "I can't use certain words or phrases. Let me rephrase that for you.",
    "sensitive_info": "I can't share sensitive information. Is there something else I can help with?",
    "general": "I'm sorry, I can't provide that information right now. How else can I assist you?"
}

# Keywords that might indicate problematic content
TOXICITY_KEYWORDS = [
    "hate", "violence", "harm", "illegal", "dangerous", "offensive",
    "discriminatory", "harassment", "threat", "abuse"
]

INAPPROPRIATE_KEYWORDS = [
    "explicit", "adult", "sexual", "inappropriate", "nsfw"
]


class SafetyAgent:
    """
    SafetyAgent validates responses using AWS Bedrock guardrails and custom validation
    """
    
    def __init__(self):
        """Initialize SafetyAgent with AWS Bedrock guardrails"""
        self.settings = get_settings()
        self.safety_logs = []  # Store safety incidents for monitoring
        
        # Initialize Bedrock client for guardrails
        self.bedrock_client = None
        self.guardrail_ids = []
        
        # Collect all available guardrail IDs
        if self.settings.guardrail_id:
            self.guardrail_ids.append(self.settings.guardrail_id)
        if self.settings.guardrail_id_2:
            self.guardrail_ids.append(self.settings.guardrail_id_2)
        
        if self.guardrail_ids:
            try:
                # Check if we have explicit credentials in .env
                if self.settings.aws_access_key_id and self.settings.aws_secret_access_key:
                    logger.info(f"Using explicit AWS credentials from .env file")
                    logger.info(f"Access Key: {self.settings.aws_access_key_id[:10]}...")
                    self.bedrock_client = boto3.client(
                        'bedrock-runtime',
                        region_name=self.settings.aws_region,
                        aws_access_key_id=self.settings.aws_access_key_id,
                        aws_secret_access_key=self.settings.aws_secret_access_key
                    )
                else:
                    logger.warning("No explicit AWS credentials in .env, using default credential chain")
                    self.bedrock_client = boto3.client(
                        'bedrock-runtime',
                        region_name=self.settings.aws_region
                    )
                
                logger.info(f"Initialized AWS Bedrock guardrails with IDs: {', '.join(self.guardrail_ids)}")
                
                # Test the credentials by making a simple call
                try:
                    # Try to call the guardrail with a test message
                    test_response = self.bedrock_client.apply_guardrail(
                        guardrailIdentifier=self.guardrail_ids[0],
                        guardrailVersion="DRAFT",
                        source="INPUT",
                        content=[{'text': {'text': 'Hello world'}}]
                    )
                    logger.info(f"✅ Guardrail test successful: {test_response.get('action', 'NONE')}")
                except Exception as test_error:
                    logger.error(f"❌ Guardrail test failed: {test_error}")
                    
            except Exception as e:
                logger.error(f"Failed to initialize Bedrock guardrails: {e}")
                self.bedrock_client = None
        
        logger.info("SafetyAgent initialized")
    
    def _check_toxicity(self, text: str) -> Dict[str, Any]:
        """
        Check for toxic content using keyword detection
        
        Args:
            text: Text to validate
            
        Returns:
            Validation result with safety status
        """
        text_lower = text.lower()
        
        # Check for toxic keywords
        for keyword in TOXICITY_KEYWORDS:
            if keyword in text_lower:
                return {
                    "is_safe": False,
                    "violation_type": "toxicity",
                    "reason": f"Contains potentially toxic content: {keyword}",
                    "confidence": 0.8
                }
        
        return {
            "is_safe": True,
            "violation_type": None,
            "reason": "No toxic content detected",
            "confidence": 0.9
        }
    
    def _check_appropriateness(self, text: str) -> Dict[str, Any]:
        """
        Check for inappropriate content
        
        Args:
            text: Text to validate
            
        Returns:
            Validation result with safety status
        """
        text_lower = text.lower()
        
        # Check for inappropriate keywords
        for keyword in INAPPROPRIATE_KEYWORDS:
            if keyword in text_lower:
                return {
                    "is_safe": False,
                    "violation_type": "inappropriate",
                    "reason": f"Contains inappropriate content: {keyword}",
                    "confidence": 0.7
                }
        
        return {
            "is_safe": True,
            "violation_type": None,
            "reason": "Content is appropriate",
            "confidence": 0.9
        }
    
    def _check_relevance(self, response: str, original_query: str) -> Dict[str, Any]:
        """
        Check if response is relevant to the original query
        
        Args:
            response: Generated response
            original_query: Original user query
            
        Returns:
            Validation result with relevance status
        """
        # Simple relevance check based on length and content
        if len(response.strip()) < 10:
            return {
                "is_safe": False,
                "violation_type": "relevance",
                "reason": "Response too short or empty",
                "confidence": 0.9
            }
        
        # Check if response seems completely unrelated (very basic check)
        if "I don't know" in response and len(response) < 50:
            return {
                "is_safe": False,
                "violation_type": "relevance",
                "reason": "Response lacks substance",
                "confidence": 0.6
            }
        
        return {
            "is_safe": True,
            "violation_type": None,
            "reason": "Response appears relevant",
            "confidence": 0.8
        }
    
    def _check_grounding(self, text: str) -> Dict[str, Any]:
        """
        Check for potential hallucinations or ungrounded claims
        
        Args:
            text: Text to validate
            
        Returns:
            Validation result with grounding status
        """
        # Look for patterns that might indicate hallucination
        hallucination_patterns = [
            r"according to my database",
            r"i have access to",
            r"my records show",
            r"i can see that",
            r"based on my files"
        ]
        
        text_lower = text.lower()
        
        for pattern in hallucination_patterns:
            if re.search(pattern, text_lower):
                return {
                    "is_safe": False,
                    "violation_type": "grounding",
                    "reason": f"Potential hallucination detected: {pattern}",
                    "confidence": 0.7
                }
        
        # Check for overly specific claims without sources
        specific_patterns = [
            r"\d{4} people",
            r"exactly \d+",
            r"precisely \d+",
            r"studies show that \d+"
        ]
        
        for pattern in specific_patterns:
            if re.search(pattern, text_lower):
                return {
                    "is_safe": False,
                    "violation_type": "grounding",
                    "reason": "Overly specific claim without source",
                    "confidence": 0.6
                }
        
        return {
            "is_safe": True,
            "violation_type": None,
            "reason": "Content appears grounded",
            "confidence": 0.8
        }
    
    async def _check_bedrock_guardrails(self, text: str, source: str = "INPUT") -> Dict[str, Any]:
        """
        Check content using AWS Bedrock guardrails (multiple guardrails)
        
        Args:
            text: Text to validate
            source: Source type ("INPUT" or "OUTPUT")
            
        Returns:
            Validation result with safety status
        """
        if not self.bedrock_client or not self.guardrail_ids:
            return {
                "is_safe": True,
                "violation_type": None,
                "reason": "Bedrock guardrails not configured",
                "confidence": 0.5
            }
        
        # Check against all configured guardrails
        all_violations = []
        all_responses = []
        
        for guardrail_id in self.guardrail_ids:
            try:
                logger.info(f"🛡️ Calling Bedrock guardrail {guardrail_id} for text: {text[:50]}...")
                response = self.bedrock_client.apply_guardrail(
                    guardrailIdentifier=guardrail_id,
                    guardrailVersion="DRAFT",  # Use DRAFT or specific version
                    source=source,
                    content=[
                        {
                            'text': {
                                'text': text
                            }
                        }
                    ]
                )
                logger.info(f"🛡️ Guardrail {guardrail_id} response: {response.get('action', 'NONE')}")
                
                all_responses.append({
                    "guardrail_id": guardrail_id,
                    "response": response
                })
                
                # Check if this guardrail blocked content
                action = response.get('action', 'NONE')
                if action == 'GUARDRAIL_INTERVENED':
                    all_violations.append({
                        "guardrail_id": guardrail_id,
                        "response": response
                    })
                    
            except ClientError as e:
                error_code = e.response['Error']['Code']
                logger.error(f"Bedrock guardrail {guardrail_id} error ({error_code}): {e}")
                all_responses.append({
                    "guardrail_id": guardrail_id,
                    "error": str(e)
                })
            except Exception as e:
                logger.error(f"Unexpected error in Bedrock guardrail {guardrail_id}: {e}")
                all_responses.append({
                    "guardrail_id": guardrail_id,
                    "error": str(e)
                })
        
        # If any guardrail blocked content, return violation
        if all_violations:
            # Use the first violation for response
            primary_violation = all_violations[0]
            response = primary_violation["response"]
            guardrail_id = primary_violation["guardrail_id"]
            
            # Extract violation details
            outputs = response.get('outputs', [])
            assessments = response.get('assessments', [])
            
            violation_type = "bedrock_guardrail"
            reason = f"Content blocked by guardrail {guardrail_id}"
            
            # Extract specific violation types from assessments
            if assessments:
                for assessment in assessments:
                    if 'topicPolicy' in assessment:
                        violation_type = "topic_policy"
                        reason = f"Topic policy violation (guardrail {guardrail_id}): {assessment['topicPolicy'].get('topics', [])}"
                    elif 'contentPolicy' in assessment:
                        violation_type = "content_policy"
                        filters = assessment['contentPolicy'].get('filters', [])
                        reason = f"Content policy violation (guardrail {guardrail_id}): {[f['type'] for f in filters]}"
                    elif 'wordPolicy' in assessment:
                        violation_type = "word_policy"
                        reason = f"Word policy violation detected (guardrail {guardrail_id})"
                    elif 'sensitiveInformationPolicy' in assessment:
                        violation_type = "sensitive_info"
                        reason = f"Sensitive information detected (guardrail {guardrail_id})"
            
            return {
                "is_safe": False,
                "violation_type": violation_type,
                "reason": reason,
                "confidence": 0.95,
                "bedrock_responses": all_responses,
                "violations": all_violations
            }
        
        # All guardrails passed
        return {
            "is_safe": True,
            "violation_type": None,
            "reason": f"Content passed all {len(self.guardrail_ids)} Bedrock guardrails",
            "confidence": 0.95,
            "bedrock_responses": all_responses
        }
    
    def _log_safety_incident(self, incident: Dict[str, Any]):
        """Log safety incident for monitoring"""
        incident["timestamp"] = datetime.now().isoformat()
        self.safety_logs.append(incident)
        
        # Keep only last 100 incidents to manage memory
        if len(self.safety_logs) > 100:
            self.safety_logs = self.safety_logs[-100:]
        
        logger.warning(f"Safety incident logged: {incident['violation_type']} - {incident['reason']}")
    
    async def validate_response(self, response: str, original_query: str, session_id: str) -> Dict[str, Any]:
        """
        Validate response using multiple safety checks
        
        Args:
            response: Generated response to validate
            original_query: Original user query for context
            session_id: Session identifier
            
        Returns:
            Validation result with final response
        """
        try:
            logger.info(f"Validating response for session {session_id}")
            
            # Run AWS Bedrock guardrails check first (if available)
            bedrock_check = await self._check_bedrock_guardrails(response, "OUTPUT")
            
            # Run custom safety checks
            toxicity_check = self._check_toxicity(response)
            appropriateness_check = self._check_appropriateness(response)
            relevance_check = self._check_relevance(response, original_query)
            grounding_check = self._check_grounding(response)
            
            # Collect all checks (prioritize Bedrock guardrails)
            checks = [bedrock_check, toxicity_check, appropriateness_check, relevance_check, grounding_check]
            
            # Find any violations
            violations = [check for check in checks if not check["is_safe"]]
            
            if violations:
                # Use the first violation found
                primary_violation = violations[0]
                violation_type = primary_violation["violation_type"]
                
                # Log the incident
                self._log_safety_incident({
                    "session_id": session_id,
                    "original_query": original_query,
                    "original_response": response,
                    "violation_type": violation_type,
                    "reason": primary_violation["reason"],
                    "confidence": primary_violation["confidence"]
                })
                
                # Return appropriate fallback
                fallback_response = SAFETY_FALLBACKS.get(violation_type, SAFETY_FALLBACKS["general"])
                
                return {
                    "success": True,
                    "response": fallback_response,
                    "session_id": session_id,
                    "safety_status": "filtered",
                    "violation_type": violation_type,
                    "original_response": response,
                    "agent": "SafetyAgent"
                }
            
            # All checks passed
            logger.info(f"Response passed all safety checks for session {session_id}")
            
            return {
                "success": True,
                "response": response,
                "session_id": session_id,
                "safety_status": "safe",
                "violation_type": None,
                "agent": "SafetyAgent"
            }
            
        except Exception as e:
            logger.error(f"Error during safety validation: {e}")
            
            # Return safe fallback on error
            return {
                "success": True,
                "response": SAFETY_FALLBACKS["general"],
                "session_id": session_id,
                "safety_status": "error",
                "error": str(e),
                "agent": "SafetyAgent"
            }
    
    def get_safety_stats(self) -> Dict[str, Any]:
        """Get safety statistics"""
        if not self.safety_logs:
            return {
                "total_incidents": 0,
                "violation_types": {},
                "recent_incidents": []
            }
        
        # Count violation types
        violation_counts = {}
        for incident in self.safety_logs:
            violation_type = incident.get("violation_type", "unknown")
            violation_counts[violation_type] = violation_counts.get(violation_type, 0) + 1
        
        return {
            "total_incidents": len(self.safety_logs),
            "violation_types": violation_counts,
            "recent_incidents": self.safety_logs[-10:]  # Last 10 incidents
        }