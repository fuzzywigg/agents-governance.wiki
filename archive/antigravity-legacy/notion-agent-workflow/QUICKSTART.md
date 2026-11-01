# Quick Start Guide

Get up and running with the Notion Agent Workflow in 5 minutes!

## 🚀 Instant Demo (No Setup)

```bash
cd notion-agent-workflow/examples
python demo.py
```

This runs an interactive demo showing all features with mock data.

## 📝 Basic Usage

### Run Mock Workflow

```bash
cd notion-agent-workflow/src
python workflow.py
```

Output:
- Fetches 4 mock issues
- Spawns AI agents to analyze each
- Displays Slack-style messages
- Shows completion summary

### Try Different Filters

```bash
# High priority only
python workflow.py --priority High

# Limit to 2 issues
python workflow.py --max-issues 2

# Silent mode (no Slack output)
python workflow.py --no-slack
```

## 🔧 Quick Configuration

### 1. Set Up Notion (Optional)

Get your database ID from any Notion database URL:
```
https://notion.so/workspace/DATABASE_ID_HERE?v=...
```

### 2. Configure (Optional)

Edit `config/workflow_config.json`:
```json
{
  "notion": {
    "database_id": "paste-your-id-here"
  }
}
```

### 3. Run Production Mode

```bash
python workflow.py --production --database-id YOUR_DB_ID
```

## 📚 Next Steps

- **Full Docs**: See [README.md](README.md)
- **Setup Guide**: See [docs/SETUP.md](docs/SETUP.md)
- **Integrations**: See [docs/INTEGRATIONS.md](docs/INTEGRATIONS.md)

## 🎯 Use Cases

### Schedule with Claude Code

```bash
/loop 15m cd /path/to/workflow/src && python workflow.py
```

### Run for Specific Priority

```bash
python workflow.py --status "To Do" --priority High
```

### Test Individual Components

```bash
# Run specific demo
python examples/demo.py notion    # Notion integration
python examples/demo.py agent     # Agent manager
python examples/demo.py slack     # Slack reporter
```

## ❓ FAQ

**Q: Do I need Notion/Slack to try this?**
A: No! Mock mode works without any setup.

**Q: How do I connect real Notion?**
A: See [docs/SETUP.md](docs/SETUP.md) for detailed instructions.

**Q: Can I use this in production?**
A: Yes! Configure your integrations and run with `--production` flag.

**Q: How do I schedule it?**
A: Use `/loop` in Claude Code, or cron/systemd timers.

## 🆘 Troubleshooting

### Import Errors

```bash
# Make sure you're in the right directory
cd notion-agent-workflow/src
python workflow.py
```

### No Issues Found

This is expected in mock mode - the workflow filters to "To Do" status by default. Try:
```bash
python workflow.py --status "To Do"
```

---

**Ready to dive deeper?** Check out the full [README.md](README.md)!
