# QUICKSTART: Getting Started with FUZZYWIGG Agentic Workspace

## Prerequisites

- **Python 3.11+** (Check: `python3 --version`)
- **Node.js 20+** (Check: `node --version`)
- **Git** (Check: `git --version`)
- **4GB+ RAM** (for Quantum simulators)
- **macOS, Linux, or WSL2** (Windows users: use WSL2)

## Installation (5 minutes)

### Step 1: Clone Repository
```bash
git clone https://github.com/fuzzywigg/agentic-workspace.git
cd agentic-workspace
```

### Step 2: Run Setup Script
```bash
chmod +x scripts/setup.sh
./scripts/setup.sh
```

This will automatically:
- ✅ Create Python virtual environment
- ✅ Install all Python dependencies (FastAPI, Cirq, Web3.py, etc.)
- ✅ Initialize Node.js/Next.js frontend
- ✅ Create directory structure
- ✅ Initialize Git repository
- ✅ Set up environment files

### Step 3: Configure Environment
```bash
# Copy example to .env
cp .env.example .env

# Edit with your values (API keys, wallet addresses, etc.)
nano .env
```

**Critical values to set:**
- `ETH_RPC_URL` - Ethereum RPC endpoint (use Infura, Alchemy, or local)
- `WALLET_ADDRESS` - Your Ethereum address
- `JWT_SECRET` - Strong random string (min 32 chars)

## Running the System

### Terminal 1: Backend (FastAPI + Agents)
```bash
cd backend
source ../venv/bin/activate
python main.py
```

You'll see:
```
🚀 Starting server on 0.0.0.0:8000 (debug=true)
✅ Initialized 4 agents
Uvicorn running on http://0.0.0.0:8000
```

**API endpoints:**
- http://localhost:8000/ — Health check
- http://localhost:8000/docs — Interactive API docs (Swagger)
- http://localhost:8000/agents — List all agents
- http://localhost:8000/agents/{name}/status — Agent status

### Terminal 2: Frontend (Next.js + React)
```bash
cd frontend
npm run dev
```

You'll see:
```
> next dev
  ▲ Next.js 14.0.0
  - Local: http://localhost:3000
```

Open http://localhost:3000 in your browser.

### Terminal 3: Tests (Watch Mode)
```bash
cd backend
source ../venv/bin/activate
pytest tests/ -v --watch
```

## Understanding AGENTS.md

**AGENTS.md is your operating manual.** It's NOT a README—it's the persistent context that governs how agents behave.

### Key Sections:

1. **Part 1: Cognitive Architecture** — Why persistent context matters
2. **Part 2: Execution Modes** — Advisory, Generative, Transformative, Operational
3. **Part 3: Personas** — Five specialized agents and their roles
4. **Part 4: Chain-of-Thought** — How agents reason step-by-step
5. **Part 5: Pattern Library** — Good vs. bad code examples
6. **Part 6: Hard Constraints** — Rules that CANNOT be violated
7. **Part 7: Domain Protocols** — Web3, Quantum, Blockchain, Mobile
8. **Part 13: Escalation** — When and how to ask for human approval

### Visual Reference:
Open `AGENTS-v3-reference.html` in your browser for a beautifully formatted version with sidebar navigation.

## Your First Task

### 1. Check System Health
```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "quantum_ready": true,
  "blockchain_ready": true,
  "6g_enabled": true
}
```

### 2. Submit a Task to QuantumArchitectAgent
```bash
curl -X POST http://localhost:8000/agents/quantum/task \
  -H "Content-Type: application/json" \
  -d '{
    "mode": "advisory",
    "objective": "Design a Kyber key encapsulation circuit",
    "context": {}
  }'
```

### 3. Check Agent Status
```bash
curl http://localhost:8000/agents/quantum/status
```

## Development Workflow

### 1. Read AGENTS.md First
Every time you start work:
```bash
# Open AGENTS.md in your IDE
# Read Part 2 (Execution Modes) & Part 13 (Escalation)
```

### 2. Declare Execution Mode
```python
# In your agent code
🔵 OPERATING IN GENERATIVE MODE
Task: Create new quantum circuit
Artifacts: circuits/kyber.py
Reversibility: ✅ Delete file to revert
```

### 3. Create Implementation Plan
Before writing code:
```python
# Mandatory planning phase (AGENTS.md Part 4.1)
## Implementation Plan

### 1. Restatement
[Restate requirement in your own words]

### 2. Files to Modify
- circuits/kyber.py — Add Kyber KEM circuit

### 3. Testing Strategy
- Unit tests: 80%+ coverage
- Integration tests: Circuit validation

### 4. Rollback Plan
- Delete circuits/kyber.py to revert
```

### 4. Write Code
```python
# After plan is complete, implement
```

### 5. Verify Before Commit
```bash
# Run tests
pytest tests/ -v

# Type check
mypy backend/ --strict

# Lint
black backend/ --check
flake8 backend/

# Smart contracts (if Solidity)
npx hardhat test
npx slither . --json
```

### 6. Escalate if Needed
If task requires Operational mode or you're unsure:
```
🚨 ESCALATION REQUIRED

Action: Deploy to mainnet
Risk: $50k at stake, irreversible
Recommendation: Start on testnet first
Awaiting approval...
```

## Project Structure

```
fuzzywigg-agentic-workspace/
├── AGENTS.md                          # Operating manual (READ THIS)
├── AGENTS-v3-reference.html           # Visual reference
├── README.md                          # Project overview
├── backend/
│   ├── main.py                        # FastAPI entry point
│   ├── agents/                        # Agent implementations
│   │   ├── base_agent.py              # BaseAgent class
│   │   ├── quantum_agent.py
│   │   ├── blockchain_agent.py
│   │   ├── edge_agent.py
│   │   └── orchestrator.py
│   ├── services/                      # Shared services
│   ├── tasks/                         # Task definitions
│   └── tests/                         # Test suite
├── frontend/
│   ├── pages/                         # Next.js pages
│   ├── components/                    # React components
│   └── lib/                           # Frontend utilities
├── contracts/                         # Smart contracts (Solidity)
├── quantum/                           # Quantum circuits (Cirq)
├── agentic_flows/
│   ├── scratchpad.txt                 # Shared coordination state
│   ├── postmortem.md                  # Incident tracking
│   └── workflows/                     # Multi-agent workflows
└── docs/
    ├── ARCHITECTURE.md
    ├── API.md
    └── PATTERNS.md
```

## Common Commands

```bash
# Start development
./scripts/setup.sh                          # One-time setup

# Run tests
pytest tests/ -v --cov=backend              # All tests with coverage

# Format & lint
black backend/                              # Auto-format
flake8 backend/                             # Check style
mypy backend/ --strict                      # Type check

# Smart contracts
npx hardhat test                            # Run tests
npx hardhat compile                         # Compile contracts
npx hardhat run scripts/deploy.js           # Deploy

# Quantum
python quantum/circuits/nist_safe.py        # Run quantum circuits

# Deployment
./scripts/deploy.sh --testnet               # Deploy to testnet
./scripts/deploy.sh --mainnet --confirm     # Deploy to mainnet
```

## Troubleshooting

### "ModuleNotFoundError: No module named 'fastapi'"
```bash
# Activate virtual environment
source venv/bin/activate
pip install -r requirements.txt
```

### "Port 8000 already in use"
```bash
# Use different port
PORT=8001 python main.py
```

### "Cannot connect to Ethereum RPC"
```bash
# Check .env ETH_RPC_URL
# For local: http://localhost:8545
# For testnet: https://sepolia.infura.io/v3/YOUR_KEY
```

### Quantum circuit errors
```bash
# Ensure Cirq is installed
pip install cirq cirq-google

# Run quantum tests
python quantum/tests/test_circuits.py
```

## Next Steps

1. **Read AGENTS.md** — Open in VS Code, mark key sections
2. **Explore API** — Visit http://localhost:8000/docs
3. **Create First Task** — Submit a task to QuantumArchitectAgent
4. **Review Code Examples** — See AGENTS.md Part 5 (Pattern Library)
5. **Join Discord** — Link to community (if applicable)

## Getting Help

- 📖 **Read AGENTS.md** — Most questions answered there
- 🐛 **Check logs** — Backend logs show agent reasoning
- 🚨 **Use Escalation Format** — AGENTS.md Part 13
- 📝 **Check postmortem.md** — Past incidents & lessons learned

## Support

- **Docs**: `/docs/` directory
- **Issues**: GitHub Issues
- **Discussion**: GitHub Discussions
- **Email**: support@fuzzywigg.ai

---

**Status**: 🟢 Ready to Code  
**Last Updated**: 2025-12-13  
**Owner**: FUZZYWIGG-AI Ecosystem