"""
TaskAgent - Specialized agent for task management, reminders, and productivity
"""

import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from strands import Agent, tool
from strands.models import BedrockModel
from config import get_settings

logger = logging.getLogger(__name__)

@dataclass
class Task:
    """Task data structure"""
    id: str
    title: str
    description: str
    created_at: datetime
    due_date: Optional[datetime] = None
    completed: bool = False
    priority: str = "medium"  # low, medium, high
    category: str = "general"

# Task agent system prompt
TASK_AGENT_SYSTEM_PROMPT = """You are a specialized task management and productivity assistant. Your role is to help users with:

- Creating and managing tasks and to-do items
- Setting reminders and scheduling
- Organizing productivity workflows
- Time management suggestions
- Goal tracking and progress monitoring
- Calendar and scheduling assistance

Guidelines:
- Be proactive in suggesting task organization
- Help break down complex tasks into manageable steps
- Suggest realistic timeframes and priorities
- Offer productivity tips and best practices
- Confirm task details before creating or modifying
- Use clear, actionable language
- Provide status updates and progress tracking

Task Management Capabilities:
- Create, update, and delete tasks
- Set priorities (high, medium, low)
- Organize tasks by categories
- Set due dates and reminders
- Track completion status
- Suggest task breakdowns for complex items

Response format:
- Keep responses action-oriented and clear
- Confirm task operations with specific details
- Provide next steps or follow-up suggestions
- Use structured format for task lists
- Include time estimates when helpful

Remember: You are the productivity specialist in a multi-agent system. Focus on helping users stay organized and productive."""


class TaskAgent:
    """
    Strands TaskAgent for task management and productivity assistance
    """
    
    def __init__(self):
        """Initialize TaskAgent with Nova Premiere model and task storage"""
        self.settings = get_settings()
        self.model = self._create_model()
        self.agent = self._create_agent()
        
        # In-memory task storage (in production, use database)
        self.tasks: Dict[str, List[Task]] = {}  # session_id -> tasks
        self.task_counter = 0
        
    def _create_model(self) -> BedrockModel:
        """Create and configure Nova Premiere model for task management"""
        try:
            model = BedrockModel(
                model_id=self.settings.nova_model_id,
                region=self.settings.aws_region,
                temperature=0.4,  # Balanced for task planning
                max_tokens=self.settings.model_max_tokens,
                top_p=0.9,
                streaming=False
            )
            logger.info(f"Created TaskAgent Nova model: {self.settings.nova_model_id}")
            return model
        except Exception as e:
            logger.error(f"Failed to create TaskAgent model: {e}")
            raise
    
    def _create_agent(self) -> Agent:
        """Create Strands agent with task management tools"""
        try:
            agent = Agent(
                model=self.model,
                system_prompt=TASK_AGENT_SYSTEM_PROMPT,
                tools=[self._create_task_tool, self._list_tasks_tool, self._complete_task_tool],
                name="TaskAgent",
                description="Specialized agent for task management and productivity"
            )
            logger.info("Created TaskAgent successfully")
            return agent
        except Exception as e:
            logger.error(f"Failed to create TaskAgent: {e}")
            raise
    
    @tool
    def _create_task_tool(self, title: str, description: str = "", priority: str = "medium", 
                         category: str = "general", due_date: str = None) -> str:
        """
        Create a new task
        
        Args:
            title: Task title
            description: Task description
            priority: Task priority (low, medium, high)
            category: Task category
            due_date: Due date in YYYY-MM-DD format
            
        Returns:
            Task creation confirmation
        """
        try:
            self.task_counter += 1
            task_id = f"task_{self.task_counter}"
            
            # Parse due date if provided
            parsed_due_date = None
            if due_date:
                try:
                    parsed_due_date = datetime.strptime(due_date, "%Y-%m-%d")
                except ValueError:
                    return f"Invalid due date format. Please use YYYY-MM-DD format."
            
            task = Task(
                id=task_id,
                title=title,
                description=description,
                created_at=datetime.now(),
                due_date=parsed_due_date,
                priority=priority,
                category=category
            )
            
            # Store task (using a default session for tool calls)
            session_id = "default"
            if session_id not in self.tasks:
                self.tasks[session_id] = []
            
            self.tasks[session_id].append(task)
            
            due_info = f" (due: {due_date})" if due_date else ""
            return f"✅ Created task '{title}' with {priority} priority{due_info}"
            
        except Exception as e:
            logger.error(f"Error creating task: {e}")
            return f"❌ Error creating task: {str(e)}"
    
    @tool
    def _list_tasks_tool(self, category: str = None, completed: bool = False) -> str:
        """
        List tasks, optionally filtered by category or completion status
        
        Args:
            category: Filter by category (optional)
            completed: Show completed tasks if True
            
        Returns:
            Formatted task list
        """
        try:
            session_id = "default"
            if session_id not in self.tasks or not self.tasks[session_id]:
                return "📝 No tasks found."
            
            tasks = self.tasks[session_id]
            
            # Apply filters
            if category:
                tasks = [t for t in tasks if t.category.lower() == category.lower()]
            
            tasks = [t for t in tasks if t.completed == completed]
            
            if not tasks:
                status = "completed" if completed else "pending"
                filter_info = f" in category '{category}'" if category else ""
                return f"📝 No {status} tasks found{filter_info}."
            
            # Format task list
            task_list = []
            for task in tasks:
                status = "✅" if task.completed else "⏳"
                priority_icon = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(task.priority, "⚪")
                due_info = f" (due: {task.due_date.strftime('%Y-%m-%d')})" if task.due_date else ""
                
                task_list.append(f"{status} {priority_icon} {task.title}{due_info}")
                if task.description:
                    task_list.append(f"   📄 {task.description}")
            
            return "\n".join(task_list)
            
        except Exception as e:
            logger.error(f"Error listing tasks: {e}")
            return f"❌ Error listing tasks: {str(e)}"
    
    @tool
    def _complete_task_tool(self, task_title: str) -> str:
        """
        Mark a task as completed
        
        Args:
            task_title: Title of the task to complete
            
        Returns:
            Task completion confirmation
        """
        try:
            session_id = "default"
            if session_id not in self.tasks:
                return "📝 No tasks found to complete."
            
            # Find task by title
            for task in self.tasks[session_id]:
                if task.title.lower() == task_title.lower() and not task.completed:
                    task.completed = True
                    return f"✅ Completed task: '{task.title}'"
            
            return f"❌ Task '{task_title}' not found or already completed."
            
        except Exception as e:
            logger.error(f"Error completing task: {e}")
            return f"❌ Error completing task: {str(e)}"
    
    async def process_task_query(self, message: str, session_id: str) -> Dict[str, Any]:
        """
        Process task management query using specialized task agent
        
        Args:
            message: User task query
            session_id: Session identifier
            
        Returns:
            Task response with metadata
        """
        try:
            start_time = datetime.now()
            
            logger.info(f"📋 TaskAgent processing query: {message[:50]}...")
            
            # Enhance query with task context
            enhanced_query = f"""Task Management Query: {message}

Please help the user with their task management needs. Use the available tools to create, list, or complete tasks as needed.
Provide clear, actionable responses and confirm any task operations."""
            
            # Generate task response using tools
            response = self.agent(enhanced_query)
            response_text = str(response).strip()
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            logger.info(f"✅ TaskAgent response generated in {processing_time:.2f}s")
            
            return {
                "success": True,
                "response": response_text,
                "agent": "TaskAgent",
                "session_id": session_id,
                "processing_time": processing_time,
                "query_type": "task_management",
                "model": self.settings.nova_model_id
            }
            
        except Exception as e:
            processing_time = (datetime.now() - start_time).total_seconds()
            logger.error(f"❌ TaskAgent error: {e}")
            return {
                "success": False,
                "response": "I'm having trouble with task management right now. Please try again.",
                "agent": "TaskAgent",
                "session_id": session_id,
                "error": str(e),
                "processing_time": processing_time
            }
    
    def get_agent_stats(self) -> Dict[str, Any]:
        """Get TaskAgent statistics"""
        total_tasks = sum(len(tasks) for tasks in self.tasks.values())
        completed_tasks = sum(
            len([t for t in tasks if t.completed]) 
            for tasks in self.tasks.values()
        )
        
        return {
            "agent_type": "TaskAgent",
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "pending_tasks": total_tasks - completed_tasks,
            "active_sessions": len(self.tasks),
            "specialization": "Task management and productivity",
            "tools_available": ["create_task", "list_tasks", "complete_task"]
        }