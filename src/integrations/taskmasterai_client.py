import httpx
from typing import List, Dict, Any, Optional
import logging
from datetime import datetime

from src.core.config import settings

logger = logging.getLogger(__name__)


class TaskmasterAIClient:
    """TaskmasterAI API client wrapper"""
    
    def __init__(self):
        self.base_url = settings.taskmasterai_base_url
        self.headers = {
            "Authorization": f"Bearer {settings.taskmasterai_api_key}",
            "Content-Type": "application/json",
            "X-Project-ID": settings.taskmasterai_project_id or "",
        }
        self.client = httpx.AsyncClient()
    
    async def _request(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        """Make an API request"""
        url = f"{self.base_url}{endpoint}"
        
        response = await self.client.request(
            method=method,
            url=url,
            headers=self.headers,
            **kwargs
        )
        
        response.raise_for_status()
        return response.json()
    
    async def create_task(self, title: str, description: str = "",
                         priority: str = "medium", due_date: Optional[datetime] = None,
                         tags: Optional[List[str]] = None) -> Dict[str, Any]:
        """Create a new task"""
        payload = {
            "title": title,
            "description": description,
            "priority": priority,
            "project_id": settings.taskmasterai_project_id,
        }
        
        if due_date:
            payload["due_date"] = due_date.isoformat()
        if tags:
            payload["tags"] = tags
        
        return await self._request("POST", "/tasks", json=payload)
    
    async def get_task(self, task_id: str) -> Dict[str, Any]:
        """Get a task by ID"""
        return await self._request("GET", f"/tasks/{task_id}")
    
    async def list_tasks(self, status: Optional[str] = None,
                        assignee: Optional[str] = None,
                        tags: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        """List tasks with filters"""
        params = {}
        
        if status:
            params["status"] = status
        if assignee:
            params["assignee"] = assignee
        if tags:
            params["tags"] = ",".join(tags)
        if settings.taskmasterai_project_id:
            params["project_id"] = settings.taskmasterai_project_id
        
        response = await self._request("GET", "/tasks", params=params)
        return response.get("tasks", [])
    
    async def update_task(self, task_id: str, **kwargs) -> Dict[str, Any]:
        """Update a task"""
        return await self._request("PATCH", f"/tasks/{task_id}", json=kwargs)
    
    async def complete_task(self, task_id: str, notes: Optional[str] = None) -> Dict[str, Any]:
        """Mark a task as completed"""
        payload = {
            "status": "completed",
            "completed_at": datetime.utcnow().isoformat(),
        }
        
        if notes:
            payload["completion_notes"] = notes
        
        return await self._request("PATCH", f"/tasks/{task_id}", json=payload)
    
    async def assign_task(self, task_id: str, assignee_id: str) -> Dict[str, Any]:
        """Assign a task to a user"""
        payload = {"assignee_id": assignee_id}
        return await self._request("PATCH", f"/tasks/{task_id}", json=payload)
    
    async def add_comment(self, task_id: str, comment: str) -> Dict[str, Any]:
        """Add a comment to a task"""
        payload = {"comment": comment}
        return await self._request("POST", f"/tasks/{task_id}/comments", json=payload)
    
    async def create_subtask(self, parent_task_id: str, title: str, 
                           description: str = "") -> Dict[str, Any]:
        """Create a subtask"""
        payload = {
            "title": title,
            "description": description,
            "parent_task_id": parent_task_id,
            "project_id": settings.taskmasterai_project_id,
        }
        
        return await self._request("POST", "/tasks", json=payload)
    
    async def get_task_analytics(self, project_id: Optional[str] = None,
                               time_range: str = "week") -> Dict[str, Any]:
        """Get task analytics"""
        project_id = project_id or settings.taskmasterai_project_id
        
        params = {
            "project_id": project_id,
            "time_range": time_range,
        }
        
        return await self._request("GET", "/analytics/tasks", params=params)
    
    async def create_project(self, name: str, description: str = "") -> Dict[str, Any]:
        """Create a new project"""
        payload = {
            "name": name,
            "description": description,
        }
        
        return await self._request("POST", "/projects", json=payload)
    
    async def get_project(self, project_id: Optional[str] = None) -> Dict[str, Any]:
        """Get project details"""
        project_id = project_id or settings.taskmasterai_project_id
        return await self._request("GET", f"/projects/{project_id}")
    
    async def create_automation(self, name: str, trigger: Dict[str, Any],
                              actions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Create a task automation"""
        payload = {
            "name": name,
            "trigger": trigger,
            "actions": actions,
            "project_id": settings.taskmasterai_project_id,
        }
        
        return await self._request("POST", "/automations", json=payload)
    
    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()


# Note: TaskmasterAI client should be instantiated per request due to async nature
# Example usage:
# taskmasterai_client = TaskmasterAIClient()
# try:
#     task = await taskmasterai_client.create_task("Title", "Description")
# finally:
#     await taskmasterai_client.close()