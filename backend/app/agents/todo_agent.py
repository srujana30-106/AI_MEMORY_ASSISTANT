"""
Todo Agent: Handles daily to-do tasks and forgetfulness detection.
"""
from sqlalchemy.orm import Session
from openai import OpenAI
from app.config import settings
from app.models.todo import Todo
from typing import Dict, Any, List
from datetime import date


class TodoAgent:
    """Agent for managing daily to-do tasks and detecting forgotten tasks."""
    
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_MODEL
        self.functions = self._define_functions()
    
    def _define_functions(self) -> List[Dict[str, Any]]:
        """Define available functions for the agent."""
        return [
            {
                "type": "function",
                "function": {
                    "name": "check_pending_tasks",
                    "description": "Check for pending (incomplete) tasks for today or a specific date. Use this when user asks about forgotten tasks, pending tasks, or incomplete tasks.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "task_date": {
                                "type": "string",
                                "description": "Date to check tasks for (YYYY-MM-DD format). Defaults to today if not provided."
                            }
                        },
                        "required": []
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "add_task",
                    "description": "Add a new to-do task. Use this when user wants to add a task.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "task": {
                                "type": "string",
                                "description": "The task description"
                            },
                            "task_date": {
                                "type": "string",
                                "description": "Date for the task (YYYY-MM-DD format). Defaults to today if not provided."
                            }
                        },
                        "required": ["task"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "mark_task_complete",
                    "description": "Mark a task as completed. Use this when user wants to complete a task.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "task_id": {
                                "type": "integer",
                                "description": "The ID of the task to mark as complete"
                            }
                        },
                        "required": ["task_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_all_tasks",
                    "description": "Get all tasks for today or a specific date. Use this when user asks to see their tasks.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "task_date": {
                                "type": "string",
                                "description": "Date to get tasks for (YYYY-MM-DD format). Defaults to today if not provided."
                            }
                        },
                        "required": []
                    }
                }
            }
        ]
    
    def process_query(
        self,
        db: Session,
        user_query: str,
        context: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Process user query using agent with function calling.
        Returns response with actions and results.
        """
        messages = [
            {
                "role": "system",
                "content": """You are a Daily To-Do & Forgetfulness Assistant. Your role is to:
1. Help users manage their daily tasks
2. Identify forgotten or pending tasks
3. Add new tasks
4. Mark tasks as complete
5. Be encouraging and helpful

When user asks about forgotten tasks or pending tasks, check today's incomplete tasks and respond naturally.
If there are no pending tasks, respond positively and encouragingly.
Always use the available functions to perform actions."""
            },
            {
                "role": "user",
                "content": user_query
            }
        ]
        
        if context:
            messages.insert(1, {
                "role": "system",
                "content": f"Context: {context}"
            })
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=self.functions if settings.ENABLE_FUNCTION_CALLING else None,
                tool_choice="auto" if settings.ENABLE_FUNCTION_CALLING else None,
                temperature=0.7
            )
            
            message = response.choices[0].message
            
            # Handle function calls
            if message.tool_calls:
                results = []
                for tool_call in message.tool_calls:
                    function_name = tool_call.function.name
                    import json
                    if isinstance(tool_call.function.arguments, str):
                        function_args = json.loads(tool_call.function.arguments)
                    else:
                        function_args = tool_call.function.arguments
                    
                    if function_name == "check_pending_tasks":
                        result = self._check_pending_tasks(db, **function_args)
                        results.append({
                            "function": function_name,
                            "result": result
                        })
                    elif function_name == "add_task":
                        result = self._add_task(db, **function_args)
                        results.append({
                            "function": function_name,
                            "result": result
                        })
                    elif function_name == "mark_task_complete":
                        result = self._mark_task_complete(db, **function_args)
                        results.append({
                            "function": function_name,
                            "result": result
                        })
                    elif function_name == "get_all_tasks":
                        result = self._get_all_tasks(db, **function_args)
                        results.append({
                            "function": function_name,
                            "result": result
                        })
                
                # Get final response with function results
                messages.append(message)
                for result in results:
                    messages.append({
                        "role": "tool",
                        "tool_call_id": message.tool_calls[0].id,
                        "content": str(result["result"])
                    })
                
                final_response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=0.7
                )
                
                return {
                    "response": final_response.choices[0].message.content,
                    "actions": results,
                    "tasks": self._extract_tasks_from_results(results)
                }
            else:
                return {
                    "response": message.content,
                    "actions": [],
                    "tasks": []
                }
        except Exception as e:
            return {
                "response": f"I encountered an error: {str(e)}",
                "error": str(e),
                "actions": [],
                "tasks": []
            }
    
    def _check_pending_tasks(
        self,
        db: Session,
        task_date: str = None
    ) -> Dict[str, Any]:
        """Check for pending (incomplete) tasks."""
        if task_date:
            target_date = date.fromisoformat(task_date)
        else:
            target_date = date.today()
        
        pending_tasks = db.query(Todo).filter(
            Todo.task_date == target_date,
            Todo.completed == False
        ).all()
        
        return {
            "date": target_date.isoformat(),
            "pending_count": len(pending_tasks),
            "tasks": [task.to_dict() for task in pending_tasks]
        }
    
    def _add_task(
        self,
        db: Session,
        task: str,
        task_date: str = None
    ) -> Dict[str, Any]:
        """Add a new task."""
        if task_date:
            target_date = date.fromisoformat(task_date)
        else:
            target_date = date.today()
        
        todo = Todo(
            task=task,
            task_date=target_date,
            completed=False
        )
        
        db.add(todo)
        db.commit()
        db.refresh(todo)
        
        return {
            "added": True,
            "task_id": todo.id,
            "message": "Task added successfully"
        }
    
    def _mark_task_complete(
        self,
        db: Session,
        task_id: int
    ) -> Dict[str, Any]:
        """Mark a task as completed."""
        todo = db.query(Todo).filter(Todo.id == task_id).first()
        if not todo:
            return {
                "completed": False,
                "message": "Task not found"
            }
        
        todo.completed = True
        db.commit()
        
        return {
            "completed": True,
            "task_id": task_id,
            "message": "Task marked as complete"
        }
    
    def _get_all_tasks(
        self,
        db: Session,
        task_date: str = None
    ) -> Dict[str, Any]:
        """Get all tasks for a date."""
        if task_date:
            target_date = date.fromisoformat(task_date)
        else:
            target_date = date.today()
        
        tasks = db.query(Todo).filter(
            Todo.task_date == target_date
        ).all()
        
        return {
            "date": target_date.isoformat(),
            "total_count": len(tasks),
            "tasks": [task.to_dict() for task in tasks]
        }
    
    def _extract_tasks_from_results(self, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Extract tasks from function results."""
        tasks = []
        for result in results:
            if "tasks" in result["result"]:
                tasks.extend(result["result"]["tasks"])
        return tasks

