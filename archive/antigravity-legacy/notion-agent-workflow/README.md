# Notion Agent Workflow

A proof-of-concept workflow system that automatically fetches issues from Notion databases, assigns them to AI agents for analysis, and reports progress to Slack.

## 🎯 Overview

This workflow automates the process of:
1. **Fetching** issues from a Notion database
2. **Spawning** AI agents to analyze and work on each issue
3. **Reporting** progress and results to Slack
4. **Updating** Notion with agent findings

## 🏗️ Architecture

```
┌─────────────────┐
│  Notion Database│
│   (Issues)      │
└────────┬────────┘
         │
         │ 1. Fetch Issues
         ▼
┌─────────────────┐
│    Workflow     │
│  Orchestrator   │
└────────┬────────┘
         │
         │ 2. Spawn Agents
         ▼
┌─────────────────┐       ┌─────────────────┐
│  Agent Manager  │──────▶│  AI Agents      │
│                 │       │  (Claude)       │
└────────┬────────┘       └─────────────────┘
         │
         │ 3. Collect Results
         ▼
┌─────────────────┐       ┌─────────────────┐
│ Slack Reporter  │──────▶│  Slack Channel  │
│                 │       │  (#workflow)    │
└─────────────────┘       └─────────────────┘
         │
         │ 4. Update Issues
         ▼
┌─────────────────┐
│  Notion Pages   │
│  (w/ comments)  │
└─────────────────┘
```

## 📁 Project Structure

```
notion-agent-workflow/
├── src/
│   ├── notion_integration.py   # Notion API/MCP integration
│   ├── agent_manager.py        # Agent spawning and management
│   ├── slack_reporter.py       # Slack notifications
│   └── workflow.py             # Main orchestrator
├── config/
│   └── workflow_config.json    # Configuration file
├── examples/
│   └── demo.py                 # Demo script
└── docs/
    ├── SETUP.md                # Setup instructions
    └── INTEGRATIONS.md         # Integration guides
```

## 🚀 Quick Start

### 1. Mock Mode (No Setup Required)

Run the workflow with mock data to see how it works:

```bash
cd notion-agent-workflow/src
python workflow.py
```

This will:
- Use pre-defined mock issues
- Simulate agent execution
- Print Slack messages to console
- Show the complete workflow flow

### 2. Production Mode

To run with real Notion and Slack integrations:

```bash
python workflow.py \
  --production \
  --database-id YOUR_NOTION_DB_ID \
  --slack-channel "#your-channel"
```

## 📋 Usage Examples

### Basic Usage

```bash
# Fetch "To Do" issues and process them
python workflow.py

# Filter by priority
python workflow.py --priority High

# Limit number of issues
python workflow.py --max-issues 5

# Disable Slack posting
python workflow.py --no-slack
```

### Scheduled Workflow

Run the workflow every 15 minutes:

```bash
# Using Claude Code
/loop 15m cd /path/to/workflow/src && python workflow.py

# Or schedule with the built-in scheduler
python workflow.py --schedule 15
```

### Advanced Filtering

```bash
# High priority items only
python workflow.py --status "To Do" --priority High

# Specific database
python workflow.py --database-id abc123def456
```

## 🔧 Configuration

Edit `config/workflow_config.json`:

```json
{
  "notion": {
    "database_id": "your-database-id",
    "default_status_filter": "To Do",
    "max_issues_per_run": 10
  },
  "slack": {
    "webhook_url": "your-webhook-url",
    "channel": "#agent-workflow"
  },
  "agents": {
    "default_agent_type": "general-purpose",
    "max_concurrent_agents": 5
  }
}
```

## 🔌 Integrations

### Notion Integration

The workflow supports two modes:

1. **Mock Mode** (default): Uses pre-defined test data
2. **Production Mode**: Connects to Notion MCP server

To enable production mode:

1. Set up Notion MCP server in your Claude Code settings
2. Get your Notion database ID
3. Run with `--production` flag

#### Notion Database Schema

Your Notion database should have these properties:

| Property    | Type         | Required | Description                    |
|-------------|--------------|----------|--------------------------------|
| Name        | Title        | Yes      | Issue title                    |
| Description | Rich Text    | Yes      | Issue description              |
| Status      | Select       | Yes      | Current status (To Do, etc.)   |
| Priority    | Select       | No       | Priority (High, Medium, Low)   |
| Labels      | Multi-select | No       | Tags/categories                |
| Assignee    | Person       | No       | Assigned person                |

### Slack Integration

The workflow posts to Slack at key points:

1. **Workflow Start**: Summary of issues being processed
2. **Agent Results**: Individual agent analysis for each issue
3. **Workflow Complete**: Summary statistics and success rate
4. **Errors**: Error notifications if something fails

To enable Slack:

1. Create a Slack webhook or connect Slack MCP
2. Add webhook URL to config
3. Workflow will automatically post updates

## 🤖 How Agents Work

Each issue is assigned to an AI agent that:

1. **Analyzes** the issue description and context
2. **Assesses** complexity and scope
3. **Plans** implementation approach
4. **Identifies** dependencies and blockers
5. **Recommends** specific next steps

The agent's analysis is then:
- Posted to Slack for team visibility
- Added as a comment on the Notion page
- Stored in the workflow results

## 📊 Workflow Output

The workflow generates detailed JSON output:

```json
{
  "status": "success",
  "summary": {
    "total_agents": 4,
    "completed": 4,
    "running": 0,
    "failed": 0,
    "success_rate": "100%",
    "duration": "2.3s",
    "issues_processed": 4
  },
  "issues": [...],
  "results": [...]
}
```

## 🔄 Workflow Steps

1. **Fetch Issues**
   - Connect to Notion database
   - Apply status/priority filters
   - Retrieve matching issues

2. **Post to Slack**
   - Announce workflow start
   - List issues being processed

3. **Spawn Agents**
   - Create one agent per issue
   - Pass issue context to each agent
   - Update Notion status to "In Progress"

4. **Wait for Completion**
   - Monitor agent execution
   - Collect results as they complete

5. **Process Results**
   - Add agent analysis as Notion comments
   - Post results to Slack
   - Update issue tracking

6. **Generate Summary**
   - Calculate success metrics
   - Post summary to Slack
   - Return workflow results

## 🛠️ Development

### Running Tests

```bash
# Run with mock data
python workflow.py

# Test specific scenarios
python examples/demo.py
```

### Adding Custom Agent Types

Edit `agent_manager.py`:

```python
def spawn_agent_for_issue(self, issue, agent_type="custom-type"):
    # Your custom agent logic
    pass
```

### Customizing Slack Messages

Edit `slack_reporter.py`:

```python
def _format_issue_card(self, issue):
    # Customize message formatting
    pass
```

## 📝 Requirements

- Python 3.8+
- Claude Agent SDK (for production mode)
- Notion MCP server (optional, for production mode)
- Slack webhook or MCP (optional, for production mode)

## 🐛 Troubleshooting

### Notion Issues Not Found

- Verify database ID is correct
- Check status filter matches your Notion setup
- Ensure Notion MCP server is connected

### Slack Messages Not Posting

- Verify webhook URL in config
- Check channel name format (#channel-name)
- Ensure Slack permissions are configured

### Agents Not Spawning

- Check Claude Code is running
- Verify Agent SDK is available
- Review agent manager logs

## 🔮 Future Enhancements

- [ ] Support for multiple Notion databases
- [ ] Custom agent types per issue label
- [ ] Parallel agent execution with concurrency limits
- [ ] GitHub integration for code-related issues
- [ ] Jira synchronization
- [ ] Webhook triggers for real-time processing
- [ ] Web dashboard for workflow monitoring
- [ ] Agent performance analytics

## 📄 License

MIT License - See LICENSE file for details

## 🤝 Contributing

Contributions welcome! Please read CONTRIBUTING.md for guidelines.

## 📞 Support

- Issues: GitHub Issues
- Slack: #agent-workflow
- Docs: See /docs folder

---

Built with ❤️ using Claude Agent SDK
