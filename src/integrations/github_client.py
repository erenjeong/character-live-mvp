from github import Github, Repository, Issue, PullRequest
from typing import List, Optional, Dict, Any
import logging

from src.core.config import settings

logger = logging.getLogger(__name__)


class GitHubClient:
    """GitHub API client wrapper"""
    
    def __init__(self):
        self.client: Optional[Github] = None
        self._repo: Optional[Repository.Repository] = None
    
    def connect(self):
        """Initialize GitHub client"""
        if not settings.github_token:
            raise ValueError("GitHub token not configured")
        
        self.client = Github(settings.github_token)
        
        # Test connection by getting user
        try:
            user = self.client.get_user()
            logger.info(f"Connected to GitHub as: {user.login}")
        except Exception as e:
            logger.error(f"Failed to connect to GitHub: {e}")
            raise
    
    @property
    def repo(self) -> Repository.Repository:
        """Get the configured repository"""
        if not self._repo and self.client:
            if settings.github_org and settings.github_repo:
                self._repo = self.client.get_organization(settings.github_org).get_repo(settings.github_repo)
            elif settings.github_repo and "/" in settings.github_repo:
                # Handle full repo path like "owner/repo"
                self._repo = self.client.get_repo(settings.github_repo)
            else:
                raise ValueError("GitHub repository not properly configured")
        return self._repo
    
    def create_issue(self, title: str, body: str, labels: Optional[List[str]] = None, 
                    assignees: Optional[List[str]] = None) -> Issue:
        """Create a new issue"""
        kwargs = {"title": title, "body": body}
        if labels:
            kwargs["labels"] = labels
        if assignees:
            kwargs["assignees"] = assignees
            
        return self.repo.create_issue(**kwargs)
    
    def get_issue(self, issue_number: int) -> Issue:
        """Get an issue by number"""
        return self.repo.get_issue(issue_number)
    
    def list_issues(self, state: str = "open", labels: Optional[List[str]] = None, 
                   assignee: Optional[str] = None) -> List[Issue]:
        """List issues with filters"""
        kwargs = {"state": state}
        if labels:
            kwargs["labels"] = labels
        if assignee:
            kwargs["assignee"] = assignee
            
        return list(self.repo.get_issues(**kwargs))
    
    def create_pull_request(self, title: str, body: str, head: str, base: str = "main",
                          draft: bool = False) -> PullRequest:
        """Create a new pull request"""
        return self.repo.create_pull(
            title=title,
            body=body,
            head=head,
            base=base,
            draft=draft
        )
    
    def get_pull_request(self, pr_number: int) -> PullRequest:
        """Get a pull request by number"""
        return self.repo.get_pull(pr_number)
    
    def list_pull_requests(self, state: str = "open") -> List[PullRequest]:
        """List pull requests"""
        return list(self.repo.get_pulls(state=state))
    
    def create_comment(self, issue_or_pr_number: int, body: str):
        """Add a comment to an issue or PR"""
        issue = self.repo.get_issue(issue_or_pr_number)
        return issue.create_comment(body)
    
    def add_labels(self, issue_or_pr_number: int, labels: List[str]):
        """Add labels to an issue or PR"""
        issue = self.repo.get_issue(issue_or_pr_number)
        issue.add_to_labels(*labels)
    
    def assign_users(self, issue_or_pr_number: int, assignees: List[str]):
        """Assign users to an issue or PR"""
        issue = self.repo.get_issue(issue_or_pr_number)
        issue.add_to_assignees(*assignees)
    
    def close_issue(self, issue_number: int, comment: Optional[str] = None):
        """Close an issue with optional comment"""
        issue = self.repo.get_issue(issue_number)
        if comment:
            issue.create_comment(comment)
        issue.edit(state="closed")
    
    def get_workflow_runs(self, workflow_name: Optional[str] = None, 
                         status: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get workflow runs"""
        kwargs = {}
        if workflow_name:
            # Find workflow ID by name
            workflows = self.repo.get_workflows()
            for workflow in workflows:
                if workflow.name == workflow_name:
                    kwargs["workflow_id"] = workflow.id
                    break
        
        if status:
            kwargs["status"] = status
            
        runs = self.repo.get_workflow_runs(**kwargs)
        return [
            {
                "id": run.id,
                "name": run.name,
                "status": run.status,
                "conclusion": run.conclusion,
                "created_at": run.created_at,
                "html_url": run.html_url,
            }
            for run in runs
        ]


# Global GitHub client instance
github_client = GitHubClient()