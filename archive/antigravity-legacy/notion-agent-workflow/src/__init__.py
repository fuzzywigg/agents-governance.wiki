"""
Notion Agent Workflow

A workflow system that fetches issues from Notion databases,
assigns them to AI agents, and reports progress to Slack.
"""

__version__ = "1.0.0"
__author__ = "Built with Claude Agent SDK"

from .notion_integration import NotionClient, NotionIssue
from .agent_manager import AgentManager, AgentStatus, AgentResult
from .slack_reporter import SlackReporter
from .workflow import NotionAgentWorkflow

__all__ = [
    "NotionClient",
    "NotionIssue",
    "AgentManager",
    "AgentStatus",
    "AgentResult",
    "SlackReporter",
    "NotionAgentWorkflow",
]
