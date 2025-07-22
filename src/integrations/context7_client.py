import httpx
from typing import List, Dict, Any, Optional
import logging

from src.core.config import settings

logger = logging.getLogger(__name__)


class Context7Client:
    """Context7 API client wrapper"""
    
    def __init__(self):
        self.base_url = settings.context7_base_url
        self.headers = {
            "Authorization": f"Bearer {settings.context7_api_key}",
            "Content-Type": "application/json",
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
    
    async def create_context(self, name: str, description: str, 
                           metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Create a new context"""
        payload = {
            "name": name,
            "description": description,
            "workspace_id": settings.context7_workspace_id,
        }
        
        if metadata:
            payload["metadata"] = metadata
        
        return await self._request("POST", "/contexts", json=payload)
    
    async def get_context(self, context_id: str) -> Dict[str, Any]:
        """Get a context by ID"""
        return await self._request("GET", f"/contexts/{context_id}")
    
    async def list_contexts(self, workspace_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """List all contexts in a workspace"""
        workspace_id = workspace_id or settings.context7_workspace_id
        params = {"workspace_id": workspace_id} if workspace_id else {}
        
        response = await self._request("GET", "/contexts", params=params)
        return response.get("contexts", [])
    
    async def update_context(self, context_id: str, **kwargs) -> Dict[str, Any]:
        """Update a context"""
        return await self._request("PATCH", f"/contexts/{context_id}", json=kwargs)
    
    async def add_content(self, context_id: str, content: str, 
                         content_type: str = "text", metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Add content to a context"""
        payload = {
            "content": content,
            "content_type": content_type,
        }
        
        if metadata:
            payload["metadata"] = metadata
        
        return await self._request("POST", f"/contexts/{context_id}/content", json=payload)
    
    async def search_contexts(self, query: str, workspace_id: Optional[str] = None,
                            limit: int = 10) -> List[Dict[str, Any]]:
        """Search contexts"""
        workspace_id = workspace_id or settings.context7_workspace_id
        
        params = {
            "q": query,
            "limit": limit,
        }
        
        if workspace_id:
            params["workspace_id"] = workspace_id
        
        response = await self._request("GET", "/search/contexts", params=params)
        return response.get("results", [])
    
    async def create_embedding(self, text: str, model: str = "default") -> List[float]:
        """Create an embedding for text"""
        payload = {
            "text": text,
            "model": model,
        }
        
        response = await self._request("POST", "/embeddings", json=payload)
        return response.get("embedding", [])
    
    async def find_similar(self, context_id: str, query: str, 
                          limit: int = 5) -> List[Dict[str, Any]]:
        """Find similar content within a context"""
        params = {
            "q": query,
            "limit": limit,
        }
        
        response = await self._request("GET", f"/contexts/{context_id}/similar", params=params)
        return response.get("results", [])
    
    async def delete_context(self, context_id: str) -> Dict[str, Any]:
        """Delete a context"""
        return await self._request("DELETE", f"/contexts/{context_id}")
    
    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()


# Note: Context7 client should be instantiated per request due to async nature
# Example usage:
# context7_client = Context7Client()
# try:
#     context = await context7_client.create_context("Name", "Description")
# finally:
#     await context7_client.close()