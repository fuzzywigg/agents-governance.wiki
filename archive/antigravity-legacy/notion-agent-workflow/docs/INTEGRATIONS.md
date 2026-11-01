# Integration Guide

Advanced integration patterns for the Notion Agent Workflow.

## Notion MCP Integration

### Loading Notion MCP Tools

When Notion MCP tools are available, the workflow will automatically use them. The tools are accessed through the ToolSearch mechanism in Claude Code.

### Example: Query Database

```python
# In notion_integration.py - production mode example

def _fetch_from_notion_mcp(self, filters=None):
    """Fetch using Notion MCP tools"""
    
    # Build filter object
    notion_filter = {
        "and": [
            {
                "property": "Status",
                "select": {
                    "equals": filters.get('status', 'To Do')
                }
            }
        ]
    }
    
    if filters.get('priority'):
        notion_filter["and"].append({
            "property": "Priority",
            "select": {
                "equals": filters['priority']
            }
        })
    
    # Call Notion MCP tool
    result = mcp_notion_query_database(
        database_id=self.database_id,
        filter=notion_filter,
        sorts=[{
            "property": "Priority",
            "direction": "ascending"
        }]
    )
    
    # Parse results
    issues = []
    for page in result.get('results', []):
        issues.append(self._parse_notion_page(page))
    
    return issues
```

### Example: Update Page

```python
def update_issue_status(self, issue_id, new_status):
    """Update using Notion MCP"""
    
    mcp_notion_update_page(
        page_id=issue_id,
        properties={
            "Status": {
                "select": {
                    "name": new_status
                }
            }
        }
    )
```

### Example: Add Comment

```python
def add_comment(self, issue_id, comment):
    """Add comment using Notion MCP"""
    
    mcp_notion_add_comment(
        page_id=issue_id,
        rich_text=[{
            "type": "text",
            "text": {
                "content": comment
            }
        }]
    )
```

## Slack MCP Integration

### Loading Slack MCP Tools

The workflow can use Slack MCP tools for richer integration beyond webhooks.

### Example: Post Rich Message

```python
def _send_message(self, message):
    """Send using Slack MCP"""
    
    mcp_slack_post_message(
        channel=message['channel'],
        blocks=message['blocks'],
        text="Fallback text for notifications"
    )
```

### Example: Update Message

```python
def update_workflow_status(self, message_ts, new_status):
    """Update an existing message"""
    
    mcp_slack_update_message(
        channel=self.channel,
        ts=message_ts,
        blocks=[
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"Status: {new_status}"
                }
            }
        ]
    )
```

### Example: Add Reaction

```python
def mark_as_completed(self, message_ts):
    """Add checkmark reaction"""
    
    mcp_slack_add_reaction(
        channel=self.channel,
        timestamp=message_ts,
        name="white_check_mark"
    )
```

## GitHub Integration

Extend the workflow to create GitHub issues or pull requests.

### Example: Create GitHub Issue

```python
from github_integration import GitHubClient

class EnhancedWorkflow(NotionAgentWorkflow):
    def __init__(self, *args, github_repo=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.github = GitHubClient(repo=github_repo)
    
    def sync_to_github(self, notion_issue, agent_result):
        """Create GitHub issue from Notion issue"""
        
        github_issue = self.github.create_issue(
            title=notion_issue.title,
            body=f"""
## From Notion

{notion_issue.description}

## Agent Analysis

{agent_result.output}

---
Notion: {notion_issue.url}
Priority: {notion_issue.priority}
Labels: {', '.join(notion_issue.labels)}
            """,
            labels=notion_issue.labels
        )
        
        # Link back to Notion
        self.notion.add_comment(
            notion_issue.id,
            f"GitHub issue created: {github_issue['html_url']}"
        )
```

## Jira Integration

Sync issues between Notion and Jira.

### Example: Bidirectional Sync

```python
class JiraNotionSync:
    def __init__(self, jira_client, notion_client):
        self.jira = jira_client
        self.notion = notion_client
    
    def sync_jira_to_notion(self, jira_issue_key):
        """Import Jira issue to Notion"""
        
        jira_issue = self.jira.get_issue(jira_issue_key)
        
        notion_page = self.notion.create_page(
            database_id=self.notion.database_id,
            properties={
                "Name": {"title": [{"text": {"content": jira_issue.summary}}]},
                "Description": {"rich_text": [{"text": {"content": jira_issue.description}}]},
                "Priority": {"select": {"name": jira_issue.priority}},
                "Labels": {"multi_select": [{"name": label} for label in jira_issue.labels]},
            }
        )
        
        return notion_page
```

## Custom Agent Types

Create specialized agents for different issue types.

### Example: Bug Fix Agent

```python
class SpecializedAgentManager(AgentManager):
    def spawn_agent_for_issue(self, issue, agent_type=None):
        """Spawn specialized agent based on issue type"""
        
        # Determine agent type from labels
        if "bug" in issue.labels:
            agent_type = "bug-fixer"
            prompt = self._generate_bug_fix_prompt(issue)
        elif "feature" in issue.labels:
            agent_type = "feature-builder"
            prompt = self._generate_feature_prompt(issue)
        elif "docs" in issue.labels:
            agent_type = "documentation"
            prompt = self._generate_docs_prompt(issue)
        else:
            agent_type = "general-purpose"
            prompt = self._generate_agent_prompt(issue)
        
        # Spawn with appropriate type
        return super().spawn_agent_for_issue(issue, agent_type)
    
    def _generate_bug_fix_prompt(self, issue):
        return f"""
You are a bug-fixing specialist agent.

Issue: {issue.title}
Description: {issue.description}

Your tasks:
1. Analyze the bug report
2. Identify potential root causes
3. Search the codebase for related code
4. Propose specific fixes
5. Suggest regression tests

Provide a detailed analysis with code snippets.
"""
```

## Webhook Triggers

Set up webhooks to trigger the workflow automatically.

### Example: Notion Webhook Handler

```python
from flask import Flask, request
import json

app = Flask(__name__)

@app.route('/webhook/notion', methods=['POST'])
def notion_webhook():
    """Handle Notion database updates"""
    
    payload = request.json
    
    # Check if it's a new issue
    if payload.get('type') == 'page_created':
        page_id = payload['page']['id']
        
        # Run workflow for this specific issue
        workflow = NotionAgentWorkflow(mock_mode=False)
        result = workflow.run_single_issue(page_id)
        
        return json.dumps(result), 200
    
    return json.dumps({"status": "ignored"}), 200

if __name__ == '__main__':
    app.run(port=8080)
```

### Example: Slack Slash Command

```python
@app.route('/slack/command', methods=['POST'])
def slack_command():
    """Handle /notion-workflow command"""
    
    command = request.form.get('text', '')
    
    if command == 'run':
        # Run workflow
        workflow = NotionAgentWorkflow(mock_mode=False)
        workflow.run()
        
        return json.dumps({
            "response_type": "in_channel",
            "text": "🚀 Workflow started! Check #agent-workflow for updates."
        })
    
    elif command.startswith('issue '):
        # Run for specific issue
        issue_id = command.split()[1]
        workflow.run_single_issue(issue_id)
        
        return json.dumps({
            "response_type": "in_channel",
            "text": f"🎯 Processing issue {issue_id}"
        })
```

## Database Schema Migrations

Handle different Notion database schemas.

### Example: Schema Adapter

```python
class NotionSchemaAdapter:
    """Adapt different Notion schemas to standard format"""
    
    def __init__(self, schema_mapping):
        self.mapping = schema_mapping
    
    def parse_issue(self, notion_page):
        """Parse with custom schema"""
        props = notion_page['properties']
        
        return NotionIssue(
            id=notion_page['id'],
            title=self._extract_property(
                props, 
                self.mapping.get('title', 'Name')
            ),
            description=self._extract_property(
                props,
                self.mapping.get('description', 'Description')
            ),
            # ... more fields
        )

# Usage
custom_schema = {
    'title': 'Task Name',
    'description': 'Details',
    'status': 'Current Status',
    'priority': 'Importance'
}

adapter = NotionSchemaAdapter(custom_schema)
```

## Agent Result Storage

Store agent results in different backends.

### Example: PostgreSQL Storage

```python
import psycopg2

class PostgresResultStore:
    def __init__(self, connection_string):
        self.conn = psycopg2.connect(connection_string)
    
    def store_result(self, result):
        """Store agent result in database"""
        
        with self.conn.cursor() as cur:
            cur.execute("""
                INSERT INTO agent_results 
                (issue_id, agent_id, status, output, created_at)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                result.issue_id,
                result.agent_id,
                result.status.value,
                result.output,
                result.completed_at
            ))
        self.conn.commit()
    
    def get_results_for_issue(self, issue_id):
        """Retrieve all results for an issue"""
        
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT * FROM agent_results 
                WHERE issue_id = %s 
                ORDER BY created_at DESC
            """, (issue_id,))
            return cur.fetchall()
```

## Monitoring & Observability

Add monitoring to the workflow.

### Example: Prometheus Metrics

```python
from prometheus_client import Counter, Histogram, start_http_server

# Metrics
issues_processed = Counter('workflow_issues_processed', 'Number of issues processed')
workflow_duration = Histogram('workflow_duration_seconds', 'Workflow execution time')
agent_failures = Counter('workflow_agent_failures', 'Number of agent failures')

class MonitoredWorkflow(NotionAgentWorkflow):
    def run(self, *args, **kwargs):
        """Run with metrics tracking"""
        
        with workflow_duration.time():
            result = super().run(*args, **kwargs)
        
        # Update metrics
        issues_processed.inc(result['summary']['issues_processed'])
        agent_failures.inc(result['summary']['failed'])
        
        return result

# Start metrics server
start_http_server(8000)
```

## Advanced Scheduling

### Example: Priority-Based Scheduling

```python
import schedule
import time

def high_priority_workflow():
    """Run for high priority items every 5 minutes"""
    workflow = NotionAgentWorkflow(mock_mode=False)
    workflow.run(priority_filter="High", max_issues=5)

def medium_priority_workflow():
    """Run for medium priority every hour"""
    workflow = NotionAgentWorkflow(mock_mode=False)
    workflow.run(priority_filter="Medium", max_issues=10)

# Schedule
schedule.every(5).minutes.do(high_priority_workflow)
schedule.every(1).hour.do(medium_priority_workflow)

while True:
    schedule.run_pending()
    time.sleep(60)
```

## Multi-Tenant Support

Handle multiple Notion workspaces.

### Example: Workspace Router

```python
class MultiTenantWorkflow:
    def __init__(self):
        self.workflows = {}
    
    def register_workspace(self, workspace_id, database_id, slack_channel):
        """Register a new workspace"""
        
        self.workflows[workspace_id] = NotionAgentWorkflow(
            notion_database_id=database_id,
            slack_channel=slack_channel,
            mock_mode=False
        )
    
    def run_for_workspace(self, workspace_id):
        """Run workflow for specific workspace"""
        
        if workspace_id in self.workflows:
            return self.workflows[workspace_id].run()
        
        raise ValueError(f"Unknown workspace: {workspace_id}")
    
    def run_all(self):
        """Run for all workspaces"""
        
        results = {}
        for workspace_id, workflow in self.workflows.items():
            results[workspace_id] = workflow.run()
        
        return results
```

---

These integration patterns can be mixed and matched based on your needs. Start simple and add complexity as required.
