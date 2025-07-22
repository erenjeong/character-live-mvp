import httpx
from typing import List, Dict, Any, Optional
import logging
from datetime import datetime

from src.core.config import settings

logger = logging.getLogger(__name__)


class LinearClient:
    """Linear API client wrapper using GraphQL"""
    
    def __init__(self):
        self.api_url = "https://api.linear.app/graphql"
        self.headers = {
            "Authorization": f"{settings.linear_api_key}",
            "Content-Type": "application/json",
        }
        self.client = httpx.AsyncClient()
    
    async def _execute_query(self, query: str, variables: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Execute a GraphQL query"""
        payload = {"query": query}
        if variables:
            payload["variables"] = variables
        
        response = await self.client.post(
            self.api_url,
            json=payload,
            headers=self.headers
        )
        response.raise_for_status()
        
        data = response.json()
        if "errors" in data:
            logger.error(f"Linear API error: {data['errors']}")
            raise Exception(f"Linear API error: {data['errors']}")
        
        return data["data"]
    
    async def create_issue(self, title: str, description: str = "", 
                          priority: int = 3, team_id: Optional[str] = None) -> Dict[str, Any]:
        """Create a new issue in Linear"""
        team_id = team_id or settings.linear_team_id
        
        mutation = """
        mutation CreateIssue($input: IssueCreateInput!) {
            issueCreate(input: $input) {
                success
                issue {
                    id
                    identifier
                    title
                    description
                    priority
                    state {
                        name
                    }
                    url
                }
            }
        }
        """
        
        variables = {
            "input": {
                "title": title,
                "description": description,
                "priority": priority,
                "teamId": team_id,
            }
        }
        
        result = await self._execute_query(mutation, variables)
        return result["issueCreate"]["issue"]
    
    async def get_issue(self, issue_id: str) -> Dict[str, Any]:
        """Get an issue by ID or identifier"""
        query = """
        query GetIssue($id: String!) {
            issue(id: $id) {
                id
                identifier
                title
                description
                priority
                state {
                    name
                }
                assignee {
                    name
                    email
                }
                labels {
                    nodes {
                        name
                        color
                    }
                }
                comments {
                    nodes {
                        body
                        createdAt
                        user {
                            name
                        }
                    }
                }
                url
            }
        }
        """
        
        result = await self._execute_query(query, {"id": issue_id})
        return result["issue"]
    
    async def list_issues(self, state: Optional[str] = None, 
                         assignee_id: Optional[str] = None,
                         team_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """List issues with filters"""
        team_id = team_id or settings.linear_team_id
        
        query = """
        query ListIssues($filter: IssueFilter) {
            issues(filter: $filter) {
                nodes {
                    id
                    identifier
                    title
                    description
                    priority
                    state {
                        name
                    }
                    assignee {
                        name
                        email
                    }
                    createdAt
                    updatedAt
                    url
                }
            }
        }
        """
        
        filter_obj = {}
        if team_id:
            filter_obj["team"] = {"id": {"eq": team_id}}
        if state:
            filter_obj["state"] = {"name": {"eq": state}}
        if assignee_id:
            filter_obj["assignee"] = {"id": {"eq": assignee_id}}
        
        result = await self._execute_query(query, {"filter": filter_obj} if filter_obj else None)
        return result["issues"]["nodes"]
    
    async def update_issue(self, issue_id: str, **kwargs) -> Dict[str, Any]:
        """Update an issue"""
        mutation = """
        mutation UpdateIssue($id: String!, $input: IssueUpdateInput!) {
            issueUpdate(id: $id, input: $input) {
                success
                issue {
                    id
                    identifier
                    title
                    description
                    priority
                    state {
                        name
                    }
                    url
                }
            }
        }
        """
        
        # Build update input from kwargs
        update_input = {}
        if "title" in kwargs:
            update_input["title"] = kwargs["title"]
        if "description" in kwargs:
            update_input["description"] = kwargs["description"]
        if "priority" in kwargs:
            update_input["priority"] = kwargs["priority"]
        if "state_id" in kwargs:
            update_input["stateId"] = kwargs["state_id"]
        if "assignee_id" in kwargs:
            update_input["assigneeId"] = kwargs["assignee_id"]
        
        variables = {
            "id": issue_id,
            "input": update_input
        }
        
        result = await self._execute_query(mutation, variables)
        return result["issueUpdate"]["issue"]
    
    async def add_comment(self, issue_id: str, body: str) -> Dict[str, Any]:
        """Add a comment to an issue"""
        mutation = """
        mutation AddComment($issueId: String!, $body: String!) {
            commentCreate(input: {issueId: $issueId, body: $body}) {
                success
                comment {
                    id
                    body
                    createdAt
                    user {
                        name
                    }
                }
            }
        }
        """
        
        variables = {
            "issueId": issue_id,
            "body": body
        }
        
        result = await self._execute_query(mutation, variables)
        return result["commentCreate"]["comment"]
    
    async def get_teams(self) -> List[Dict[str, Any]]:
        """Get all teams"""
        query = """
        query GetTeams {
            teams {
                nodes {
                    id
                    name
                    key
                    description
                }
            }
        }
        """
        
        result = await self._execute_query(query)
        return result["teams"]["nodes"]
    
    async def get_users(self) -> List[Dict[str, Any]]:
        """Get all users"""
        query = """
        query GetUsers {
            users {
                nodes {
                    id
                    name
                    email
                    active
                }
            }
        }
        """
        
        result = await self._execute_query(query)
        return result["users"]["nodes"]
    
    async def get_workflow_states(self, team_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get workflow states for a team"""
        team_id = team_id or settings.linear_team_id
        
        query = """
        query GetWorkflowStates($teamId: String!) {
            team(id: $teamId) {
                states {
                    nodes {
                        id
                        name
                        type
                        position
                        color
                    }
                }
            }
        }
        """
        
        result = await self._execute_query(query, {"teamId": team_id})
        return result["team"]["states"]["nodes"]
    
    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()


# Note: Linear client should be instantiated per request due to async nature
# Example usage:
# linear_client = LinearClient()
# try:
#     issue = await linear_client.create_issue("Title", "Description")
# finally:
#     await linear_client.close()