"""
Notion Integration Module

This module handles fetching issues from Notion databases.
It supports both:
- Mock data mode for testing
- Real Notion MCP integration
"""

import json
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime


@dataclass
class NotionIssue:
    """Represents an issue from Notion"""
    id: str
    title: str
    description: str
    status: str
    priority: str
    assignee: Optional[str]
    labels: List[str]
    created_at: str
    url: str

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "priority": self.priority,
            "assignee": self.assignee,
            "labels": self.labels,
            "created_at": self.created_at,
            "url": self.url
        }


class NotionClient:
    """Client for interacting with Notion"""

    def __init__(self, use_mock: bool = True, database_id: Optional[str] = None):
        """
        Initialize Notion client

        Args:
            use_mock: If True, use mock data instead of real Notion API
            database_id: Notion database ID to query (required for real integration)
        """
        self.use_mock = use_mock
        self.database_id = database_id

    def _get_mock_issues(self) -> List[NotionIssue]:
        """Get mock issues for testing"""
        return [
            NotionIssue(
                id="issue-001",
                title="Fix authentication bug in login flow",
                description="Users are experiencing intermittent login failures. Need to investigate session management and token refresh logic.",
                status="To Do",
                priority="High",
                assignee=None,
                labels=["bug", "authentication", "backend"],
                created_at="2026-04-10T10:00:00Z",
                url="https://notion.so/mock-issue-001"
            ),
            NotionIssue(
                id="issue-002",
                title="Implement dark mode toggle",
                description="Add a dark mode theme toggle to the user settings page. Should persist user preference.",
                status="To Do",
                priority="Medium",
                assignee=None,
                labels=["feature", "frontend", "ui"],
                created_at="2026-04-10T11:30:00Z",
                url="https://notion.so/mock-issue-002"
            ),
            NotionIssue(
                id="issue-003",
                title="Optimize database queries for dashboard",
                description="Dashboard is loading slowly due to inefficient queries. Need to add proper indexing and query optimization.",
                status="To Do",
                priority="High",
                assignee=None,
                labels=["performance", "database", "backend"],
                created_at="2026-04-10T09:15:00Z",
                url="https://notion.so/mock-issue-003"
            ),
            NotionIssue(
                id="issue-004",
                title="Write API documentation for v2 endpoints",
                description="Document all new v2 API endpoints with examples and parameter descriptions.",
                status="To Do",
                priority="Low",
                assignee=None,
                labels=["documentation", "api"],
                created_at="2026-04-10T14:00:00Z",
                url="https://notion.so/mock-issue-004"
            )
        ]

    def _fetch_from_notion_mcp(self, filters: Optional[Dict] = None) -> List[NotionIssue]:
        """
        Fetch issues from Notion using MCP tools

        This is a placeholder showing how to integrate with Notion MCP tools.
        When Notion MCP tools are available, replace this with actual tool calls.

        Example using Notion MCP tools (when available):
        ```python
        # Use mcp__notion__query_database tool
        result = mcp_notion_query_database(
            database_id=self.database_id,
            filter=filters or {"property": "Status", "select": {"equals": "To Do"}}
        )

        # Parse results into NotionIssue objects
        issues = []
        for page in result.get('results', []):
            issues.append(self._parse_notion_page(page))
        return issues
        ```
        """
        # Placeholder - in real implementation, call Notion MCP tools here
        print("🔌 Note: Connect Notion MCP server to fetch real data")
        print(f"   Database ID: {self.database_id}")
        print(f"   Filters: {filters}")
        return []

    def _parse_notion_page(self, page: Dict) -> NotionIssue:
        """Parse a Notion page into a NotionIssue object"""
        props = page.get('properties', {})

        return NotionIssue(
            id=page.get('id', ''),
            title=self._extract_title(props.get('Name', {})),
            description=self._extract_rich_text(props.get('Description', {})),
            status=self._extract_select(props.get('Status', {})),
            priority=self._extract_select(props.get('Priority', {})),
            assignee=self._extract_person(props.get('Assignee', {})),
            labels=self._extract_multi_select(props.get('Labels', {})),
            created_at=page.get('created_time', ''),
            url=page.get('url', '')
        )

    def _extract_title(self, prop: Dict) -> str:
        """Extract title from Notion property"""
        if prop.get('type') == 'title':
            title_list = prop.get('title', [])
            return ''.join([t.get('plain_text', '') for t in title_list])
        return ''

    def _extract_rich_text(self, prop: Dict) -> str:
        """Extract rich text from Notion property"""
        if prop.get('type') == 'rich_text':
            text_list = prop.get('rich_text', [])
            return ''.join([t.get('plain_text', '') for t in text_list])
        return ''

    def _extract_select(self, prop: Dict) -> str:
        """Extract select value from Notion property"""
        if prop.get('type') == 'select':
            select = prop.get('select', {})
            return select.get('name', '') if select else ''
        return ''

    def _extract_multi_select(self, prop: Dict) -> List[str]:
        """Extract multi-select values from Notion property"""
        if prop.get('type') == 'multi_select':
            return [opt.get('name', '') for opt in prop.get('multi_select', [])]
        return []

    def _extract_person(self, prop: Dict) -> Optional[str]:
        """Extract person from Notion property"""
        if prop.get('type') == 'people':
            people = prop.get('people', [])
            return people[0].get('name', '') if people else None
        return None

    def fetch_issues(
        self,
        status_filter: Optional[str] = "To Do",
        priority_filter: Optional[str] = None,
        limit: Optional[int] = None
    ) -> List[NotionIssue]:
        """
        Fetch issues from Notion database

        Args:
            status_filter: Filter by status (e.g., "To Do", "In Progress")
            priority_filter: Filter by priority (e.g., "High", "Medium", "Low")
            limit: Maximum number of issues to return

        Returns:
            List of NotionIssue objects
        """
        if self.use_mock:
            issues = self._get_mock_issues()
        else:
            filters = {}
            if status_filter:
                filters['status'] = status_filter
            if priority_filter:
                filters['priority'] = priority_filter
            issues = self._fetch_from_notion_mcp(filters)

        # Apply filters to mock data
        if status_filter and self.use_mock:
            issues = [i for i in issues if i.status == status_filter]
        if priority_filter:
            issues = [i for i in issues if i.priority == priority_filter]

        # Apply limit
        if limit:
            issues = issues[:limit]

        return issues

    def update_issue_status(self, issue_id: str, new_status: str) -> bool:
        """
        Update the status of an issue in Notion

        Args:
            issue_id: The Notion page ID
            new_status: New status value

        Returns:
            True if successful, False otherwise
        """
        if self.use_mock:
            print(f"📝 Mock: Updated issue {issue_id} status to '{new_status}'")
            return True

        # Real implementation would use Notion MCP tools:
        # mcp_notion_update_page(page_id=issue_id, properties={"Status": {"select": {"name": new_status}}})
        return False

    def add_comment(self, issue_id: str, comment: str) -> bool:
        """
        Add a comment to a Notion page

        Args:
            issue_id: The Notion page ID
            comment: Comment text to add

        Returns:
            True if successful, False otherwise
        """
        if self.use_mock:
            print(f"💬 Mock: Added comment to issue {issue_id}: {comment[:50]}...")
            return True

        # Real implementation would use Notion MCP tools:
        # mcp_notion_add_comment(page_id=issue_id, rich_text=comment)
        return False
