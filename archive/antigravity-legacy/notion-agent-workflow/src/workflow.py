"""
Notion Agent Workflow

Main orchestrator that coordinates fetching issues from Notion,
spawning agents to work on them, and reporting results to Slack.
"""

import time
from typing import List, Dict, Any, Optional
from datetime import datetime

from notion_integration import NotionClient, NotionIssue
from agent_manager import AgentManager, AgentStatus
from slack_reporter import SlackReporter


class NotionAgentWorkflow:
    """Orchestrates the end-to-end workflow"""

    def __init__(
        self,
        notion_database_id: Optional[str] = None,
        slack_channel: Optional[str] = None,
        mock_mode: bool = True
    ):
        """
        Initialize the workflow

        Args:
            notion_database_id: Notion database ID to query
            slack_channel: Slack channel for posting updates
            mock_mode: If True, use mock data and simulated execution
        """
        self.mock_mode = mock_mode
        self.notion = NotionClient(use_mock=mock_mode, database_id=notion_database_id)
        self.agent_manager = AgentManager(mock_mode=mock_mode)
        self.slack = SlackReporter(mock_mode=mock_mode, channel=slack_channel)

    def run(
        self,
        status_filter: str = "To Do",
        priority_filter: Optional[str] = None,
        max_issues: Optional[int] = None,
        post_to_slack: bool = True
    ) -> Dict[str, Any]:
        """
        Run the complete workflow

        Args:
            status_filter: Filter issues by status (e.g., "To Do")
            priority_filter: Filter issues by priority (e.g., "High")
            max_issues: Maximum number of issues to process
            post_to_slack: Whether to post updates to Slack

        Returns:
            Workflow execution summary
        """
        print("🚀 Starting Notion Agent Workflow")
        print(f"   Mode: {'MOCK' if self.mock_mode else 'PRODUCTION'}")
        print(f"   Status Filter: {status_filter}")
        print(f"   Priority Filter: {priority_filter or 'None'}")
        print(f"   Max Issues: {max_issues or 'No limit'}\n")

        workflow_start = datetime.now()

        try:
            # Step 1: Fetch issues from Notion
            print("📋 Step 1: Fetching issues from Notion...")
            issues = self.notion.fetch_issues(
                status_filter=status_filter,
                priority_filter=priority_filter,
                limit=max_issues
            )
            print(f"   Found {len(issues)} issues\n")

            if not issues:
                print("ℹ️  No issues found matching the criteria")
                return {
                    "status": "success",
                    "issues_found": 0,
                    "agents_spawned": 0,
                    "duration": "0s"
                }

            # Step 2: Post workflow start to Slack
            if post_to_slack:
                print("📤 Step 2: Posting to Slack...")
                self.slack.post_workflow_start(issues)
                print()

            # Step 3: Spawn agents for each issue
            print("🤖 Step 3: Spawning agents for issues...")
            agent_ids = []
            issue_map = {}  # Map agent_id to issue

            for i, issue in enumerate(issues, 1):
                print(f"   [{i}/{len(issues)}] Spawning agent for: {issue.title}")
                agent_id = self.agent_manager.spawn_agent_for_issue(issue)
                agent_ids.append(agent_id)
                issue_map[agent_id] = issue

                # Update Notion issue status to "In Progress"
                self.notion.update_issue_status(issue.id, "In Progress")

            print(f"   Spawned {len(agent_ids)} agents\n")

            # Step 4: Wait for agents to complete
            print("⏳ Step 4: Waiting for agents to complete...")
            results = self.agent_manager.wait_for_completion(agent_ids)
            print(f"   All agents completed\n")

            # Step 5: Process results and update Notion
            print("📝 Step 5: Processing results and updating Notion...")
            for result in results:
                issue = issue_map[result.agent_id]
                print(f"   Processing result for: {issue.title}")

                # Add agent analysis as a comment to the Notion page
                comment = f"""🤖 Agent Analysis (ID: {result.agent_id})

{result.output}

---
Completed at: {result.completed_at}
Status: {result.status.value}
"""
                self.notion.add_comment(issue.id, comment)

                # Post individual result to Slack
                if post_to_slack:
                    self.slack.post_agent_result(result, issue)

            print()

            # Step 6: Generate and post summary
            print("📊 Step 6: Generating workflow summary...")
            summary = self.agent_manager.generate_summary()

            workflow_duration = (datetime.now() - workflow_start).total_seconds()
            summary['duration'] = f"{workflow_duration:.1f}s"
            summary['issues_processed'] = len(issues)

            if post_to_slack:
                self.slack.post_workflow_summary(summary, results)

            print("\n✅ Workflow completed successfully!")
            print(f"   Duration: {summary['duration']}")
            print(f"   Issues processed: {summary['issues_processed']}")
            print(f"   Agents completed: {summary['completed']}")
            print(f"   Success rate: {summary['success_rate']}\n")

            return {
                "status": "success",
                "summary": summary,
                "issues": [i.to_dict() for i in issues],
                "results": [r.to_dict() for r in results]
            }

        except Exception as e:
            print(f"\n❌ Error during workflow execution: {str(e)}\n")

            if post_to_slack:
                self.slack.post_error(
                    str(e),
                    {
                        "status_filter": status_filter,
                        "priority_filter": priority_filter or "None"
                    }
                )

            return {
                "status": "error",
                "error": str(e),
                "duration": f"{(datetime.now() - workflow_start).total_seconds():.1f}s"
            }

    def run_single_issue(self, issue_id: str) -> Dict[str, Any]:
        """
        Run workflow for a single specific issue

        Args:
            issue_id: The Notion issue ID

        Returns:
            Workflow result
        """
        print(f"🎯 Running workflow for single issue: {issue_id}\n")

        # In mock mode, find from mock data
        # In production, fetch from Notion by ID
        all_issues = self.notion.fetch_issues()
        issue = next((i for i in all_issues if i.id == issue_id), None)

        if not issue:
            return {
                "status": "error",
                "error": f"Issue {issue_id} not found"
            }

        agent_id = self.agent_manager.spawn_agent_for_issue(issue)
        result = self.agent_manager.get_agent_status(agent_id)

        if result:
            self.notion.add_comment(issue.id, f"Agent analysis:\n\n{result.output}")
            self.slack.post_agent_result(result, issue)

        return {
            "status": "success",
            "issue": issue.to_dict(),
            "result": result.to_dict() if result else None
        }

    def schedule_workflow(
        self,
        interval_minutes: int = 15,
        status_filter: str = "To Do",
        priority_filter: Optional[str] = None
    ):
        """
        Schedule the workflow to run at regular intervals

        This would typically be used with a scheduler like cron or
        Claude Code's /loop command.

        Args:
            interval_minutes: How often to run the workflow
            status_filter: Status filter for issues
            priority_filter: Priority filter for issues
        """
        print(f"⏰ Scheduling workflow to run every {interval_minutes} minutes")
        print(f"   Status filter: {status_filter}")
        print(f"   Priority filter: {priority_filter or 'None'}\n")

        print("💡 To schedule this workflow, use one of these methods:\n")
        print(f"   1. Claude Code /loop command:")
        print(f"      /loop {interval_minutes}m python workflow.py\n")
        print(f"   2. Cron job:")
        print(f"      */{interval_minutes} * * * * cd /path/to/workflow && python workflow.py\n")
        print(f"   3. Systemd timer:")
        print(f"      Create a systemd service and timer unit\n")

        # For demonstration in mock mode
        if self.mock_mode:
            print("   Running one iteration for demonstration...\n")
            self.run(
                status_filter=status_filter,
                priority_filter=priority_filter,
                post_to_slack=True
            )


def main():
    """Main entry point for the workflow"""
    import argparse

    parser = argparse.ArgumentParser(
        description="Notion Agent Workflow - Fetch issues and assign them to AI agents"
    )
    parser.add_argument(
        "--status",
        default="To Do",
        help="Filter issues by status (default: 'To Do')"
    )
    parser.add_argument(
        "--priority",
        help="Filter issues by priority (e.g., 'High', 'Medium', 'Low')"
    )
    parser.add_argument(
        "--max-issues",
        type=int,
        help="Maximum number of issues to process"
    )
    parser.add_argument(
        "--database-id",
        help="Notion database ID"
    )
    parser.add_argument(
        "--slack-channel",
        default="#agent-workflow",
        help="Slack channel for updates (default: #agent-workflow)"
    )
    parser.add_argument(
        "--production",
        action="store_true",
        help="Run in production mode (use real Notion/Slack APIs)"
    )
    parser.add_argument(
        "--no-slack",
        action="store_true",
        help="Disable Slack posting"
    )
    parser.add_argument(
        "--schedule",
        type=int,
        help="Schedule workflow to run every N minutes"
    )

    args = parser.parse_args()

    # Create workflow instance
    workflow = NotionAgentWorkflow(
        notion_database_id=args.database_id,
        slack_channel=args.slack_channel,
        mock_mode=not args.production
    )

    # Run workflow
    if args.schedule:
        workflow.schedule_workflow(
            interval_minutes=args.schedule,
            status_filter=args.status,
            priority_filter=args.priority
        )
    else:
        result = workflow.run(
            status_filter=args.status,
            priority_filter=args.priority,
            max_issues=args.max_issues,
            post_to_slack=not args.no_slack
        )

        # Print final result
        import json
        print("\n" + "="*80)
        print("WORKFLOW RESULT")
        print("="*80)
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
