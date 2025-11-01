# 🎤 Enhanced Strands Voice Bot - 2 Agent Architecture

## 🚀 **Project Overview**

**Branch:** `voice-bot-2-agents`  
**Framework:** AWS Strands Multi-Agent System  
**Architecture:** Enhanced 2-Agent Orchestration  
**Version:** 2.0  

This is an advanced voice assistant powered by AWS Strands framework, featuring a sophisticated 2-agent architecture with enhanced analytics, performance monitoring, and real-time processing capabilities.

---

## 🧠 **Strands Multi-Agent Architecture**

### **Agent Composition**
- **🤖 ChatAgent** - Strands-powered conversational AI using Nova Premiere
- **🛡️ SafetyAgent** - Strands-powered content validation using Bedrock Guardrails
- **🎯 Orchestrator v2.0** - Enhanced multi-agent coordinator with analytics

### **Processing Pipeline**
```
User Input → Enhanced Orchestrator → Multi-Stage Processing
                     ↓
    ┌─────────────────┼─────────────────┐
    ↓                 ↓                 ↓
Stage 1:         Stage 2:         Stage 3:
Input            Chat             Safety
Validation       Generation       Validation
    ↓                 ↓                 ↓
Sanitization → Strands ChatAgent → Strands SafetyAgent
    ↓                 ↓                 ↓
    └─────────────────┼─────────────────┘
                     ↓
              Stage 4: Response
              Finalization + Analytics
                     ↓
              Enhanced Response → User
```

---

## ✨ **Enhanced Features**

### **🔥 New in Version 2.0**
- **Agent Performance Metrics** - Real-time agent performance tracking
- **Processing Stage Analytics** - Detailed pipeline stage monitoring
- **Session Analytics** - Enhanced conversation tracking
- **Multi-Agent Coordination** - Improved orchestrator with error handling
- **Health Monitoring** - Comprehensive system health dashboard
- **Response Time Optimization** - Agent-level performance optimization

### **📊 Analytics & Monitoring**
- **Agent Success Rates** - Individual agent performance metrics
- **Processing Time Breakdown** - Stage-by-stage timing analysis
- **Safety Violation Tracking** - Detailed safety incident logging
- **Session Management** - Enhanced conversation context handling
- **System Health Dashboard** - Real-time system status monitoring

### **🛡️ Enhanced Safety**
- **Multi-Layer Validation** - Bedrock Guardrails + Custom validation
- **Violation Analytics** - Detailed safety incident tracking
- **Fallback Optimization** - Improved safety response generation
- **Real-time Monitoring** - Live safety violation tracking

---

## 🏗️ **Technical Architecture**

### **Strands Framework Integration**
```python
# Enhanced Orchestrator with Analytics
class VoiceAssistantOrchestrator:
    def __init__(self):
        # Initialize Strands agents
        self.chat_agent = ChatAgent()          # Strands ChatAgent
        self.safety_agent = SafetyAgent()      # Strands SafetyAgent
        
        # Enhanced metrics tracking
        self.agent_metrics = {
            AgentType.CHAT_AGENT: AgentMetrics(AgentType.CHAT_AGENT),
            AgentType.SAFETY_AGENT: AgentMetrics(AgentType.SAFETY_AGENT)
        }
        
        # Processing stage tracking
        self.processing_stages = [
            ProcessingStage.INPUT_VALIDATION,
            ProcessingStage.CHAT_GENERATION,
            ProcessingStage.SAFETY_VALIDATION,
            ProcessingStage.RESPONSE_FINALIZATION
        ]
```

### **Agent Performance Metrics**
```python
@dataclass
class AgentMetrics:
    agent_type: AgentType
    total_requests: int = 0
    successful_requests: int = 0
    failed_requests: int = 0
    average_response_time: float = 0.0
    last_request_time: Optional[datetime] = None
```

### **Enhanced Session Management**
```python
@dataclass
class ConversationSession:
    session_id: str
    created_at: datetime
    last_activity: datetime
    message_count: int = 0
    agent_interactions: List[Dict[str, Any]] = field(default_factory=list)
    safety_violations: int = 0
    processing_stages: List[ProcessingStage] = field(default_factory=list)
```

---

## 🚀 **Getting Started**

### **Prerequisites**
- Python 3.8+
- AWS Account with Bedrock access
- AWS Strands SDK
- Valid AWS credentials

### **Installation**
```bash
# Clone and switch to enhanced branch
git clone <repository>
cd alexa-voice-assistant
git checkout voice-bot-2-agents

# Install enhanced dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your AWS credentials and settings
```

### **Configuration**
```env
# AWS Configuration
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key
GUARDRAIL_ID=your_guardrail_id
GUARDRAIL_ID_2=your_second_guardrail_id

# Enhanced Application Settings
DEBUG=True
LOG_LEVEL=INFO
SESSION_TIMEOUT=3600

# Strands Model Configuration
NOVA_MODEL_ID=amazon.nova-micro-v1:0
MODEL_TEMPERATURE=0.7
MODEL_MAX_TOKENS=2048
MODEL_TOP_P=0.9
```

### **Running the Application**
```bash
# Start the enhanced voice bot
python main.py

# Or using uvicorn directly
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

---

## 📊 **Enhanced API Endpoints**

### **Core Endpoints**
- `POST /api/chat` - Enhanced chat with agent metrics
- `POST /api/clear` - Clear conversation with analytics
- `GET /api/health` - Enhanced system health with agent metrics
- `GET /api/session/{session_id}` - Detailed session information

### **New Analytics Endpoints**
- `GET /api/analytics` - Detailed agent analytics
- `GET /api/metrics` - Real-time performance metrics
- `GET /api/agents/status` - Individual agent status

### **Enhanced Response Format**
```json
{
  "success": true,
  "response": "Hello! How can I help you today?",
  "session_id": "session_123",
  "safety_status": "safe",
  "processing_time": 2.34,
  "agent_metrics": {
    "chat_agent": {
      "processing_time": 1.85,
      "success": true,
      "model": "amazon.nova-micro-v1:0"
    },
    "safety_agent": {
      "processing_time": 0.49,
      "success": true,
      "guardrails_used": 2
    }
  },
  "strands_metadata": {
    "framework": "AWS Strands",
    "agent_count": 2,
    "orchestrator_version": "2.0",
    "total_stages": 4,
    "session_messages": 5,
    "safety_violations": 0
  }
}
```

---

## 📈 **Performance Monitoring**

### **Agent Performance Metrics**
- **Response Time Tracking** - Individual agent timing
- **Success Rate Monitoring** - Agent reliability metrics
- **Error Rate Analysis** - Failure pattern identification
- **Throughput Measurement** - Requests per second tracking

### **System Health Dashboard**
```json
{
  "status": "healthy",
  "framework": "AWS Strands Multi-Agent",
  "version": "2.0",
  "uptime_seconds": 3600,
  "total_requests": 150,
  "overall_success_rate": 98.67,
  "agents": {
    "chat_agent": {
      "status": "active",
      "type": "Strands ChatAgent",
      "success_rate": 99.2,
      "avg_response_time": 1.85
    },
    "safety_agent": {
      "status": "active",
      "type": "Strands SafetyAgent",
      "success_rate": 98.1,
      "avg_response_time": 0.45
    }
  }
}
```

---

## 🔧 **Development & Testing**

### **Running Tests**
```bash
# Run system integration tests
python test_system.py

# Test individual agents
python -m pytest tests/test_agents.py

# Performance testing
python -m pytest tests/test_performance.py
```

### **Development Mode**
```bash
# Start with hot reload
uvicorn app:app --reload --log-level debug

# Enable detailed logging
export LOG_LEVEL=DEBUG
python main.py
```

---

## 🐳 **Docker Deployment**

### **Docker Compose**
```bash
# Build and run with Docker
docker-compose up --build

# Run in background
docker-compose up -d
```

### **Production Deployment**
```bash
# Build production image
docker build -t voice-bot-2-agents .

# Run production container
docker run -p 8000:8000 --env-file .env voice-bot-2-agents
```

---

## 📋 **Changelog - Version 2.0**

### **🆕 New Features**
- Enhanced Strands multi-agent orchestrator
- Real-time agent performance metrics
- Processing stage analytics
- Session interaction tracking
- Comprehensive health monitoring
- Agent-level error handling
- Enhanced safety violation tracking

### **🔧 Improvements**
- Optimized response times
- Better error handling and recovery
- Enhanced logging and monitoring
- Improved session management
- Better agent coordination
- Enhanced safety validation

### **📊 Analytics**
- Agent performance dashboards
- Real-time metrics collection
- Processing time breakdowns
- Success rate tracking
- Safety incident analytics

---

## 🤝 **Contributing**

### **Development Workflow**
1. Create feature branch from `voice-bot-2-agents`
2. Implement changes with tests
3. Update documentation
4. Submit pull request

### **Code Standards**
- Follow PEP 8 style guidelines
- Add type hints for all functions
- Include comprehensive docstrings
- Write unit tests for new features
- Update analytics for new metrics

---

## 📞 **Support**

For issues, questions, or contributions:
- **Branch:** `voice-bot-2-agents`
- **Framework:** AWS Strands Multi-Agent
- **Version:** 2.0
- **Architecture:** Enhanced 2-Agent System

---

## 🏆 **Key Achievements**

- ✅ **Enhanced Multi-Agent Architecture** - Sophisticated 2-agent coordination
- ✅ **Real-time Analytics** - Comprehensive performance monitoring
- ✅ **Optimized Performance** - Sub-3 second response times
- ✅ **Advanced Safety** - Multi-layer content validation
- ✅ **Production Ready** - Docker deployment with monitoring
- ✅ **Scalable Design** - Easy to add new agents and capabilities

**The Enhanced Strands Voice Bot represents the next generation of multi-agent AI systems with comprehensive analytics and monitoring capabilities.**