# Setup Guide

This guide walks you through setting up the Notion Agent Workflow for production use.

## Prerequisites

- Python 3.8 or higher
- Claude Code CLI or Desktop App
- Access to a Notion workspace
- Slack workspace (optional)

## Installation Steps

### 1. Set Up Python Environment

```bash
# Navigate to the workflow directory
cd notion-agent-workflow

# Create a virtual environment (optional but recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies (when available)
pip install -r requirements.txt
```

### 2. Configure Notion Integration

#### Option A: Using Notion MCP Server (Recommended)

1. **Install Notion MCP Server**

   The Notion MCP server should be configured in your Claude Code settings.

2. **Get Your Database ID**

   - Open your Notion database
   - Click "Share" → "Copy link"
   - Extract the ID from the URL:
     ```
     https://notion.so/workspace/DATABASE_ID?v=...
                                 ^^^^^^^^^^^^
     ```

3. **Update Configuration**

   Edit `config/workflow_config.json`:
   ```json
   {
     "notion": {
       "database_id": "YOUR_DATABASE_ID_HERE"
     }
   }
   ```

#### Option B: Using Notion API Directly

1. **Create Notion Integration**
   - Go to https://www.notion.so/my-integrations
   - Click "New integration"
   - Give it a name (e.g., "Agent Workflow")
   - Copy the Internal Integration Token

2. **Share Database with Integration**
   - Open your Notion database
   - Click "Share" → "Invite"
   - Search for your integration name
   - Grant access

3. **Add Token to Environment**
   ```bash
   export NOTION_API_TOKEN="your_token_here"
   ```

### 3. Configure Slack Integration (Optional)

#### Option A: Using Slack Webhook

1. **Create Incoming Webhook**
   - Go to https://api.slack.com/apps
   - Create new app or select existing
   - Navigate to "Incoming Webhooks"
   - Activate and create webhook
   - Copy webhook URL

2. **Update Configuration**
   ```json
   {
     "slack": {
       "webhook_url": "https://hooks.slack.com/services/YOUR/WEBHOOK/URL",
       "channel": "#agent-workflow"
     }
   }
   ```

#### Option B: Using Slack MCP Server

1. **Install Slack MCP Server**
   Configure in Claude Code settings

2. **Update Configuration**
   ```json
   {
     "slack": {
       "channel": "#agent-workflow"
     }
   }
   ```

### 4. Prepare Your Notion Database

Create or update a Notion database with these properties:

| Property Name | Property Type | Options/Notes                          |
|---------------|---------------|----------------------------------------|
| Name          | Title         | Required - Issue title                 |
| Description   | Text          | Required - Issue details               |
| Status        | Select        | Options: To Do, In Progress, Done      |
| Priority      | Select        | Options: High, Medium, Low             |
| Labels        | Multi-select  | Optional - Tags like "bug", "feature"  |
| Assignee      | Person        | Optional - Who's working on it         |

### 5. Test the Setup

#### Test with Mock Data

```bash
cd src
python workflow.py
```

You should see:
- Mock issues being loaded
- Agents being spawned
- Slack messages printed to console
- Workflow completion summary

#### Test with Real Data

```bash
python workflow.py \
  --production \
  --database-id YOUR_DB_ID \
  --max-issues 1
```

This will:
- Fetch 1 real issue from Notion
- Spawn a real agent to analyze it
- Post results to Slack (if configured)
- Add analysis as Notion comment

## Notion Database Setup Example

Here's a template you can duplicate:

1. Create a new database in Notion
2. Add these properties:

```
┌─────────────┬──────────────┬────────────────────────┐
│ Name        │ Status       │ Priority │ Labels     │
├─────────────┼──────────────┼──────────┼────────────┤
│ Fix login   │ To Do        │ High     │ bug        │
│ Add dark    │ To Do        │ Medium   │ feature,ui │
│ Write docs  │ In Progress  │ Low      │ docs       │
└─────────────┴──────────────┴──────────┴────────────┘
```

## Claude Code Integration

### Adding to Claude Code Settings

Edit `~/.claude/settings.json` to add MCP servers:

```json
{
  "mcpServers": {
    "notion": {
      "command": "npx",
      "args": ["-y", "@notionhq/client-mcp"],
      "env": {
        "NOTION_API_KEY": "your_key_here"
      }
    },
    "slack": {
      "command": "npx",
      "args": ["-y", "@slack/mcp-server"],
      "env": {
        "SLACK_BOT_TOKEN": "your_token_here"
      }
    }
  }
}
```

### Using with /loop Command

To run the workflow every 15 minutes:

```bash
/loop 15m cd /path/to/notion-agent-workflow/src && python workflow.py --production
```

## Environment Variables

You can use environment variables instead of config files:

```bash
export NOTION_DATABASE_ID="your_db_id"
export SLACK_WEBHOOK_URL="your_webhook_url"
export SLACK_CHANNEL="#agent-workflow"
export WORKFLOW_MOCK_MODE="false"

python workflow.py
```

## Verification Checklist

- [ ] Python 3.8+ installed
- [ ] Notion database created with required properties
- [ ] Notion integration token obtained (if using API)
- [ ] Database ID extracted from Notion URL
- [ ] Slack webhook created (if using Slack)
- [ ] Config file updated with credentials
- [ ] Mock mode test successful
- [ ] Production mode test successful (1 issue)
- [ ] Notion comments appearing correctly
- [ ] Slack messages posting correctly

## Troubleshooting

### "Database not found" Error

- Verify database ID is correct
- Ensure integration has access to database
- Check Notion MCP server is running

### "Permission denied" Error

- Share database with integration
- Check API token is valid
- Verify integration permissions

### Slack Messages Not Appearing

- Test webhook URL with curl:
  ```bash
  curl -X POST -H 'Content-type: application/json' \
    --data '{"text":"Test message"}' \
    YOUR_WEBHOOK_URL
  ```
- Verify channel name format (#channel)
- Check webhook permissions

### Agents Not Executing

- Verify Claude Code is running
- Check Python version (3.8+)
- Review console for error messages
- Try mock mode first

## Next Steps

Once setup is complete:

1. Read the main [README.md](../README.md) for usage examples
2. Check [INTEGRATIONS.md](./INTEGRATIONS.md) for advanced integration patterns
3. Try the demo script: `python examples/demo.py`
4. Set up scheduled execution with /loop or cron

## Getting Help

- Check logs in console output
- Review configuration file syntax
- Test integrations individually
- Consult Notion/Slack API documentation
- Open an issue on GitHub

---

Happy automating! 🚀
