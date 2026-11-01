"""
Slack Reporter Module

Handles posting workflow updates and agent results to Slack channels.
Supports both mock mode and real Slack webhook/MCP integration.
"""

import json
from typing import List, Dict, Any, Optional
from datetime import datetime


class SlackReporter:
    """Reports workflow status and results to Slack"""

    def __init__(self, mock_mode: bool = True, webhook_url: Optional[str] = None, channel: Optional[str] = None):
        """
        Initialize Slack reporter

        Args:
            mock_mode: If True, print messages instead of sending to Slack
            webhook_url: Slack webhook URL for posting messages
            channel: Default Slack channel to post to
        """
        self.mock_mode = mock_mode
        self.webhook_url = webhook_url
        self.channel = channel or "#agent-workflow"

    def _format_issue_card(self, issue: Any) -> Dict[str, Any]:
        """
        Format a Notion issue as a Slack message block

        Args:
            issue: NotionIssue object

        Returns:
            Slack block structure
        """
        priority_emoji = {
            "High": "🔴",
            "Medium": "🟡",
            "Low": "🟢"
        }

        return {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"{priority_emoji.get(issue.priority, '⚪')} *{issue.title}*\n"
                        f"Priority: {issue.priority} | Status: {issue.status}\n"
                        f"Labels: {', '.join([f'`{l}`' for l in issue.labels])}\n"
                        f"<{issue.url}|View in Notion>"
            }
        }

    def _format_agent_result(self, result: Any, issue: Any) -> Dict[str, Any]:
        """
        Format an agent result as a Slack message block

        Args:
            result: AgentResult object
            issue: NotionIssue object

        Returns:
            Slack block structure
        """
        status_emoji = {
            "completed": "✅",
            "running": "🔄",
            "failed": "❌",
            "pending": "⏳"
        }

        emoji = status_emoji.get(result.status.value, "⚪")

        blocks = [
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"{emoji} *Agent completed analysis*\n*Issue:* {issue.title}"
                }
            },
            {
                "type": "section",
                "fields": [
                    {"type": "mrkdwn", "text": f"*Status:*\n{result.status.value}"},
                    {"type": "mrkdwn", "text": f"*Agent ID:*\n{result.agent_id}"},
                ]
            }
        ]

        # Add output summary (truncated)
        if result.output:
            summary = result.output[:500] + "..." if len(result.output) > 500 else result.output
            blocks.append({
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*Analysis Summary:*\n```{summary}```"
                }
            })

        return blocks

    def post_workflow_start(self, issues: List[Any]) -> bool:
        """
        Post a message when the workflow starts

        Args:
            issues: List of NotionIssue objects being processed

        Returns:
            True if successful
        """
        message = {
            "channel": self.channel,
            "blocks": [
                {
                    "type": "header",
                    "text": {
                        "type": "plain_text",
                        "text": "🚀 Notion Agent Workflow Started"
                    }
                },
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"Processing *{len(issues)}* issues from Notion"
                    }
                },
                {
                    "type": "divider"
                }
            ]
        }

        # Add issue cards
        for issue in issues:
            message["blocks"].append(self._format_issue_card(issue))

        return self._send_message(message)

    def post_agent_result(self, result: Any, issue: Any) -> bool:
        """
        Post an agent's result to Slack

        Args:
            result: AgentResult object
            issue: NotionIssue object

        Returns:
            True if successful
        """
        message = {
            "channel": self.channel,
            "blocks": self._format_agent_result(result, issue)
        }

        return self._send_message(message)

    def post_workflow_summary(self, summary: Dict[str, Any], results: List[Any]) -> bool:
        """
        Post a workflow completion summary

        Args:
            summary: Summary dict from AgentManager
            results: List of AgentResult objects

        Returns:
            True if successful
        """
        message = {
            "channel": self.channel,
            "blocks": [
                {
                    "type": "header",
                    "text": {
                        "type": "plain_text",
                        "text": "✨ Workflow Complete"
                    }
                },
                {
                    "type": "section",
                    "fields": [
                        {"type": "mrkdwn", "text": f"*Total Issues:*\n{summary['total_agents']}"},
                        {"type": "mrkdwn", "text": f"*Completed:*\n{summary['completed']}"},
                        {"type": "mrkdwn", "text": f"*Running:*\n{summary['running']}"},
                        {"type": "mrkdwn", "text": f"*Failed:*\n{summary['failed']}"},
                    ]
                },
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"*Success Rate:* {summary['success_rate']}"
                    }
                }
            ]
        }

        return self._send_message(message)

    def post_error(self, error_message: str, context: Optional[Dict] = None) -> bool:
        """
        Post an error message to Slack

        Args:
            error_message: Error description
            context: Additional context information

        Returns:
            True if successful
        """
        blocks = [
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": "⚠️ Workflow Error"
                }
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*Error:* {error_message}"
                }
            }
        ]

        if context:
            context_text = "\n".join([f"*{k}:* {v}" for k, v in context.items()])
            blocks.append({
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*Context:*\n{context_text}"
                }
            })

        message = {
            "channel": self.channel,
            "blocks": blocks
        }

        return self._send_message(message)

    def _send_message(self, message: Dict[str, Any]) -> bool:
        """
        Send a message to Slack

        Args:
            message: Slack message payload

        Returns:
            True if successful
        """
        if self.mock_mode:
            print("\n" + "="*80)
            print(f"📤 SLACK MESSAGE to {message.get('channel', self.channel)}")
            print("="*80)
            self._print_blocks(message.get('blocks', []))
            print("="*80 + "\n")
            return True

        # Real implementation would use Slack webhook or MCP tools
        # Example with webhook:
        # import requests
        # response = requests.post(self.webhook_url, json=message)
        # return response.status_code == 200

        # Example with Slack MCP tools (when available):
        # mcp_slack_post_message(
        #     channel=message['channel'],
        #     blocks=message['blocks']
        # )

        return False

    def _print_blocks(self, blocks: List[Dict]) -> None:
        """Print Slack blocks in a readable format (for mock mode)"""
        for block in blocks:
            block_type = block.get('type')

            if block_type == 'header':
                text = block.get('text', {}).get('text', '')
                print(f"\n{text}")
                print("-" * len(text))

            elif block_type == 'section':
                text = block.get('text', {}).get('text', '')
                if text:
                    print(text)

                fields = block.get('fields', [])
                if fields:
                    for field in fields:
                        print(field.get('text', ''))

            elif block_type == 'divider':
                print("\n" + "-"*40)

            elif block_type == 'context':
                elements = block.get('elements', [])
                for elem in elements:
                    print(elem.get('text', ''))

    def create_interactive_message(
        self,
        issue: Any,
        actions: List[str] = None
    ) -> Dict[str, Any]:
        """
        Create an interactive message with action buttons

        Args:
            issue: NotionIssue object
            actions: List of action names (e.g., ["Assign to me", "Mark as blocked"])

        Returns:
            Slack message with action buttons
        """
        if actions is None:
            actions = ["Assign Agent", "Skip", "Mark High Priority"]

        message = {
            "channel": self.channel,
            "blocks": [
                self._format_issue_card(issue),
                {
                    "type": "actions",
                    "elements": [
                        {
                            "type": "button",
                            "text": {"type": "plain_text", "text": action},
                            "action_id": f"{action.lower().replace(' ', '_')}_{issue.id}"
                        }
                        for action in actions
                    ]
                }
            ]
        }

        return message
