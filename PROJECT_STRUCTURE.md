# 📁 Enhanced Strands Voice Bot Project Structure

```
alexa-voice-assistant/ (Voice Bot with 2 Agents - Branch: voice-bot-2-agents)
├── 📄 README.md                    # Enhanced project documentation
├── 📄 requirements.txt             # Strands framework dependencies
├── 📄 .env.example                 # Environment configuration template
├── 📄 .gitignore                   # Git ignore rules
├── 📄 Dockerfile                   # Docker container configuration
├── 📄 docker-compose.yml           # Docker Compose setup
├── 📄 main.py                      # Main application entry point
├── 📄 app.py                       # FastAPI web application
├── 📄 test_system.py               # System integration tests
├── 📄 PROJECT_STRUCTURE.md         # This file
│
├── 📁 agents/                      # Enhanced Strands Multi-Agent System
│   ├── 📄 __init__.py             # Agent module exports
│   ├── 📄 chat_agent.py           # Strands ChatAgent with Nova Premiere
│   ├── 📄 safety_agent.py         # Strands SafetyAgent with Bedrock Guardrails
│   └── 📄 orchestrator.py         # Enhanced Strands Multi-Agent Orchestrator v2.0
│
├── 📁 config/                      # Configuration management
│   └── 📄 __init__.py             # Settings and configuration
│
├── 📁 models/                      # Data models and schemas
│   ├── 📄 __init__.py             # Model exports
│   └── 📄 api_models.py           # FastAPI Pydantic models
│
├── 📁 utils/                       # Utility functions
│   ├── 📄 __init__.py             # Basic utilities
│   ├── 📄 error_handler.py        # Error handling utilities
│   └── 📄 conversation.py         # Conversation management
│
├── 📁 templates/                   # HTML templates
│   └── 📄 index.html              # Main chat interface
│
├── 📁 static/                      # Static web assets
│   ├── 📄 style.css               # Application styles
│   └── 📄 app.js                  # Frontend JavaScript
│
└── 📁 scripts/                     # Deployment scripts
    ├── 📄 start.sh                # Linux/macOS startup script
    └── 📄 start.bat               # Windows startup script
```

## 🧩 Enhanced Strands Component Overview

### Core Application (`app.py`, `main.py`)
- **FastAPI Backend**: RESTful API with async Strands agent processing
- **Static File Serving**: HTML, CSS, JavaScript assets
- **Health Monitoring**: Enhanced system status with agent metrics
- **Error Handling**: Comprehensive error management with Strands integration

### Enhanced Strands Multi-Agent System (`agents/`)
- **ChatAgent**: Strands-powered conversational AI with Nova Premiere
- **SafetyAgent**: Strands-powered content validation with Bedrock Guardrails
- **Orchestrator v2.0**: Enhanced Strands multi-agent coordinator with analytics
  - Agent performance metrics
  - Processing stage tracking
  - Session analytics
  - Real-time health monitoring

### Web Interface (`templates/`, `static/`)
- **Responsive Design**: Modern, accessible chat interface
- **Voice Integration**: Web Speech API for input/output
- **Real-time Updates**: Dynamic status indicators and feedback
- **Cross-browser Support**: Compatible with modern browsers
- **Agent Status Display**: Shows Strands agent processing stages

### Configuration (`config/`)
- **Environment Management**: Settings from environment variables
- **Strands Model Configuration**: Nova Premiere and Bedrock parameters
- **Security Settings**: AWS credentials and timeouts
- **Agent Configuration**: Strands-specific settings

### Data Models (`models/`)
- **API Schemas**: Pydantic models for request/response validation
- **Type Safety**: Comprehensive type hints throughout
- **Documentation**: Auto-generated API documentation
- **Strands Metadata**: Enhanced response models with agent metrics

### Utilities (`utils/`)
- **Error Handling**: Centralized error management
- **Conversation Management**: Session and context utilities
- **Logging**: Structured logging configuration
- **Strands Integration**: Helper functions for agent coordination

### Deployment (`Dockerfile`, `docker-compose.yml`, `scripts/`)
- **Containerization**: Docker setup for easy deployment
- **Automation**: Startup scripts for different platforms
- **Environment**: Production-ready configuration
- **Strands Optimization**: Container optimized for multi-agent processing

## 🔄 Data Flow

```mermaid
graph TB
    A[User Input] --> B[Web Interface]
    B --> C[FastAPI Backend]
    C --> D[Orchestrator]
    D --> E[ChatAgent]
    E --> F[Nova Premiere]
    F --> E
    E --> D
    D --> G[SafetyAgent]
    G --> H[Strands Guardrails]
    H --> G
    G --> D
    D --> C
    C --> B
    B --> I[User Response]
```

## 🛡️ Security Architecture

```mermaid
graph LR
    A[User Input] --> B[Input Sanitization]
    B --> C[ChatAgent Processing]
    C --> D[Response Generation]
    D --> E[Safety Validation]
    E --> F{Safe?}
    F -->|Yes| G[Original Response]
    F -->|No| H[Fallback Response]
    G --> I[User Output]
    H --> I
```

## 📊 Session Management

```mermaid
graph TB
    A[New Request] --> B{Session Exists?}
    B -->|No| C[Create Session]
    B -->|Yes| D[Load Context]
    C --> E[Initialize Context]
    D --> F[Process Message]
    E --> F
    F --> G[Update Context]
    G --> H[Store Session]
    H --> I[Return Response]
```

## 🔧 Configuration Flow

1. **Environment Variables** → Load from `.env` or system
2. **Default Values** → Apply sensible defaults
3. **Validation** → Ensure required settings are present
4. **Agent Configuration** → Initialize with validated settings
5. **Runtime Updates** → Dynamic configuration where applicable

## 📈 Monitoring Points

- **Request/Response Metrics**: Processing times, success rates
- **Safety Incidents**: Violation types and frequencies
- **Session Analytics**: Duration, message counts, patterns
- **System Health**: Agent status, resource usage
- **Error Tracking**: Exception rates and types