#!/usr/bin/env python3
"""
Notion Agent Workflow - Demo Script

This script demonstrates the workflow in action with various scenarios.
Run this to see how the system works before connecting real integrations.
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from notion_integration import NotionClient, NotionIssue
from agent_manager import AgentManager, AgentStatus
from slack_reporter import SlackReporter
from workflow import NotionAgentWorkflow


def demo_basic_workflow():
    """Demonstrate basic workflow execution"""
    print("="*80)
    print("DEMO 1: Basic Workflow")
    print("="*80)
    print("\nThis demo shows the complete workflow from start to finish.\n")

    workflow = NotionAgentWorkflow(mock_mode=True)
    result = workflow.run()

    print("\n✅ Demo 1 Complete!")
    return result


def demo_filtered_workflow():
    """Demonstrate workflow with filters"""
    print("\n\n" + "="*80)
    print("DEMO 2: Filtered Workflow (High Priority Only)")
    print("="*80)
    print("\nThis demo processes only high-priority issues.\n")

    workflow = NotionAgentWorkflow(mock_mode=True)
    result = workflow.run(
        status_filter="To Do",
        priority_filter="High",
        post_to_slack=True
    )

    print("\n✅ Demo 2 Complete!")
    return result


def demo_single_issue():
    """Demonstrate processing a single issue"""
    print("\n\n" + "="*80)
    print("DEMO 3: Single Issue Processing")
    print("="*80)
    print("\nThis demo processes just one specific issue.\n")

    workflow = NotionAgentWorkflow(mock_mode=True)
    result = workflow.run_single_issue("issue-001")

    print("\n✅ Demo 3 Complete!")
    return result


def demo_notion_integration():
    """Demonstrate Notion integration features"""
    print("\n\n" + "="*80)
    print("DEMO 4: Notion Integration Features")
    print("="*80)
    print("\nThis demo shows Notion API operations.\n")

    notion = NotionClient(use_mock=True)

    print("📋 Fetching all issues...")
    all_issues = notion.fetch_issues(status_filter=None)
    print(f"   Found {len(all_issues)} total issues\n")

    print("🔍 Fetching 'To Do' issues...")
    todo_issues = notion.fetch_issues(status_filter="To Do")
    print(f"   Found {len(todo_issues)} 'To Do' issues\n")

    print("⚡ Fetching high priority issues...")
    high_priority = notion.fetch_issues(priority_filter="High")
    print(f"   Found {len(high_priority)} high priority issues\n")

    if todo_issues:
        issue = todo_issues[0]
        print(f"📝 Updating issue status: {issue.title}")
        notion.update_issue_status(issue.id, "In Progress")

        print(f"💬 Adding comment to issue...")
        notion.add_comment(issue.id, "This is a test comment from the demo script!")

    print("\n✅ Demo 4 Complete!")


def demo_agent_manager():
    """Demonstrate agent management"""
    print("\n\n" + "="*80)
    print("DEMO 5: Agent Manager Features")
    print("="*80)
    print("\nThis demo shows agent spawning and tracking.\n")

    notion = NotionClient(use_mock=True)
    agent_mgr = AgentManager(mock_mode=True)

    # Get some issues
    issues = notion.fetch_issues(status_filter="To Do", limit=3)

    print(f"🤖 Spawning agents for {len(issues)} issues...\n")
    agent_ids = []

    for issue in issues:
        print(f"   Spawning agent for: {issue.title}")
        agent_id = agent_mgr.spawn_agent_for_issue(issue)
        agent_ids.append(agent_id)

    print(f"\n📊 Agent Summary:")
    summary = agent_mgr.generate_summary()
    for key, value in summary.items():
        print(f"   {key}: {value}")

    print(f"\n📋 Checking individual agent statuses...")
    for agent_id in agent_ids:
        result = agent_mgr.get_agent_status(agent_id)
        if result:
            print(f"   {agent_id}: {result.status.value}")

    print(f"\n✅ Completed agents:")
    completed = agent_mgr.get_agents_by_status(AgentStatus.COMPLETED)
    for result in completed:
        print(f"   - Issue: {result.issue_id}")
        print(f"     Status: {result.status.value}")
        print(f"     Output length: {len(result.output)} chars")

    print("\n✅ Demo 5 Complete!")


def demo_slack_reporter():
    """Demonstrate Slack reporting"""
    print("\n\n" + "="*80)
    print("DEMO 6: Slack Reporter Features")
    print("="*80)
    print("\nThis demo shows different Slack message types.\n")

    slack = SlackReporter(mock_mode=True, channel="#demo-channel")
    notion = NotionClient(use_mock=True)
    agent_mgr = AgentManager(mock_mode=True)

    # Get some test data
    issues = notion.fetch_issues(limit=2)

    print("📤 Posting workflow start message...")
    slack.post_workflow_start(issues)

    print("\n📤 Posting agent result...")
    agent_id = agent_mgr.spawn_agent_for_issue(issues[0])
    result = agent_mgr.get_agent_status(agent_id)
    if result:
        slack.post_agent_result(result, issues[0])

    print("\n📤 Posting workflow summary...")
    summary = agent_mgr.generate_summary()
    results = agent_mgr.get_all_agents()
    slack.post_workflow_summary(summary, results)

    print("\n📤 Posting error message...")
    slack.post_error(
        "Test error message",
        {"component": "demo", "severity": "low"}
    )

    print("\n📤 Creating interactive message...")
    interactive_msg = slack.create_interactive_message(
        issues[0],
        actions=["Assign to me", "Skip this", "Mark urgent"]
    )
    print("   Interactive message created (would have buttons in Slack)")

    print("\n✅ Demo 6 Complete!")


def demo_all():
    """Run all demos"""
    print("\n" + "🎬 " + "="*76 + " 🎬")
    print("   NOTION AGENT WORKFLOW - COMPLETE DEMO SUITE")
    print("🎬 " + "="*76 + " 🎬\n")

    print("This demo suite will showcase all features of the workflow system.")
    print("All demos run in mock mode - no real APIs are called.\n")

    input("Press Enter to start Demo 1: Basic Workflow...")
    demo_basic_workflow()

    input("\nPress Enter to start Demo 2: Filtered Workflow...")
    demo_filtered_workflow()

    input("\nPress Enter to start Demo 3: Single Issue Processing...")
    demo_single_issue()

    input("\nPress Enter to start Demo 4: Notion Integration...")
    demo_notion_integration()

    input("\nPress Enter to start Demo 5: Agent Manager...")
    demo_agent_manager()

    input("\nPress Enter to start Demo 6: Slack Reporter...")
    demo_slack_reporter()

    print("\n\n" + "🎉 " + "="*76 + " 🎉")
    print("   ALL DEMOS COMPLETE!")
    print("🎉 " + "="*76 + " 🎉\n")

    print("Next Steps:")
    print("1. Review the README.md for usage instructions")
    print("2. Check docs/SETUP.md to configure real integrations")
    print("3. Run 'python workflow.py' to test with your data")
    print("4. Explore docs/INTEGRATIONS.md for advanced patterns\n")


def main():
    """Main entry point"""
    import argparse

    parser = argparse.ArgumentParser(
        description="Notion Agent Workflow Demo Script"
    )
    parser.add_argument(
        "demo",
        nargs="?",
        choices=["basic", "filtered", "single", "notion", "agent", "slack", "all"],
        default="all",
        help="Which demo to run (default: all)"
    )

    args = parser.parse_args()

    # Run selected demo
    if args.demo == "basic":
        demo_basic_workflow()
    elif args.demo == "filtered":
        demo_filtered_workflow()
    elif args.demo == "single":
        demo_single_issue()
    elif args.demo == "notion":
        demo_notion_integration()
    elif args.demo == "agent":
        demo_agent_manager()
    elif args.demo == "slack":
        demo_slack_reporter()
    else:
        demo_all()


if __name__ == "__main__":
    main()
