# FUZZYWIGG Agentic Workspace

A quantum-ready, production-grade multi-agent development environment combining:
- 🧠 AI agents (Quantum, Blockchain, Edge, Network, Orchestration)
- ⚛️ Quantum cryptography (NIST post-quantum algorithms)
- 🔗 Smart contracts (Multi-chain, security-first)
- 📱 On-device security (Mobile crypto, 6G handover)
- 🌐 Web3 integration (NFT2.me, Ethereum, Layer 2)

## Quick Start

### 1. Clone & Setup
```bash
git clone https://github.com/fuzzywigg/agentic-workspace.git
cd agentic-workspace
./scripts/setup.sh
```

### 2. Load AGENTS.md Context
- Open `AGENTS-v3-reference.html` in your browser (visual reference)
- Keep `AGENTS.md` loaded in your IDE (this is your operating manual)

### 3. Start Development
```bash
# Terminal 1: Backend (FastAPI)
cd backend
source venv/bin/activate
python main.py

# Terminal 2: Frontend (Next.js)
cd frontend
npm run dev

# Terminal 3: Tests (Watch mode)
cd backend
pytest tests/ -v --watch
```

## Architecture

### Core Components

1. **AGENTS.md** (Context Layer)
   - Persistent cognitive framework
   - Role definitions, constraints, patterns
   - Escalation protocols, validation rules

2. **Backend (FastAPI)**
   - Multi-agent orchestration engine
   - Quantum algorithm service (Cirq)
   - Blockchain interaction layer
   - Constraint validation & enforcement

3. **Frontend (Next.js/React)**
   - Real-time agent monitoring dashboard
   - Task definition & management UI
   - Code editor for agentic flows
   - Status visualization

4. **Smart Contracts (Solidity)**
   - Multi-agent coordination on-chain
   - Post-quantum cryptography foundations
   - Agent registry & permissions

5. **Quantum Module (Python/Cirq)**
   - NIST-approved post-quantum circuits
   - Circuit optimization & validation
   - Error rate estimation

6. **Agentic Flows**
   - Shared coordination state (scratchpad.txt)
   - Multi-agent workflows (YAML-defined)
   - Incident logging & recovery procedures

## Execution Modes

All agents operate in one of four modes:

| Mode | Use Case | Example |
|------|----------|---------|
| **Advisory** | Analysis & suggestions only | Architecture review |
| **Generative** | Create new artifacts | Generate code file |
| **Transformative** | Modify existing artifacts | Refactor function |
| **Operational** | Trigger external effects | Deploy to mainnet |

Default: **Advisory**. Escalate before Operational mode.

## Key Principles

✅ **Context is Persistent** — Load AGENTS.md before every session  
✅ **Constraints are Absolute** — Violations invalidate output  
✅ **Reasoning is Explicit** — Show Implementation Plan before coding  
✅ **Testing is Mandatory** — No code without 80%+ test coverage  
✅ **Security is First** — Slither 0 criticals, mypy strict mode  
✅ **Escalation is Clear** — Use defined formats, don't assume  

## Documentation

- **AGENTS.md** — Operating manual for AI agents
- **QUICKSTART.md** — First-time setup guide
- **ARCHITECTURE.md** — System design & data flow
- **API.md** — Backend API endpoints
- **PATTERNS.md** — Code examples & best practices

## Tech Stack

**Backend**: Python 3.11+, FastAPI, SQLAlchemy, Pydantic, Cirq, Web3.py  
**Frontend**: Node.js 20+, Next.js, React 18, TypeScript, TailwindCSS  
**Blockchain**: Solidity ^0.8.19, Hardhat, OpenZeppelin  
**Quantum**: Google Cirq, NIST PQC, Qualtran  
**Database**: PostgreSQL (prod), SQLite (dev)  
**Infrastructure**: Docker, AWS (planned), GoDaddy (current)  

## Testing

```bash
# All tests with coverage
pytest tests/ -v --cov=backend --cov-report=html

# Type checking
mypy backend/ --strict

# Linting
black backend/ --check
flake8 backend/

# Smart contracts
npx hardhat test
npx slither . --json

# Integration tests
pytest tests/integration/ -v
```

## Deployment

```bash
# Testnet (safe)
./scripts/deploy.sh --testnet

# Production (requires approval)
./scripts/deploy.sh --mainnet --confirm
```

## Support

- 📖 Read AGENTS.md when unsure
- 🚨 Use escalation format in part 13
- 📝 Log incidents in agentic_flows/postmortem.md
- 💬 Check docs/ for detailed guides

## License

MIT — See LICENSE file for details

---

**Status**: 🟢 Production Ready  
**Last Updated**: 2025-12-13  
**Owner**: FUZZYWIGG-AI Ecosystem (smtp.eth)