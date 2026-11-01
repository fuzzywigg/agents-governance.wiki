#!/bin/bash
# FUZZYWIGG Agentic Workspace Setup Script
# One-command initialization of entire dev environment

set -e  # Exit on error

echo "=============================================="
echo "🚀 FUZZYWIGG Agentic Workspace Setup"
echo "=============================================="
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check prerequisites
echo -e "${BLUE}📋 Checking prerequisites...${NC}"

if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3.11+ is required but not installed${NC}"
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo -e "${GREEN}✅ Python ${PYTHON_VERSION} found${NC}"

if ! command -v node &> /dev/null; then
    echo -e "${RED}❌ Node.js 20+ is required but not installed${NC}"
    exit 1
fi

NODE_VERSION=$(node --version)
echo -e "${GREEN}✅ Node.js ${NODE_VERSION} found${NC}"

if ! command -v git &> /dev/null; then
    echo -e "${RED}❌ Git is required but not installed${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Git found${NC}"
echo ""

# Setup Backend
echo -e "${BLUE}🐍 Setting up Python backend...${NC}"

if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
else
    echo "Virtual environment already exists"
fi

source venv/bin/activate

echo "Installing Python dependencies..."
pip install --upgrade pip setuptools wheel > /dev/null 2>&1

# Create requirements.txt if it doesn't exist
if [ ! -f "requirements.txt" ]; then
    echo "📝 Creating requirements.txt..."
    cat > requirements.txt << 'EOF'
# Core
fastapi==0.104.1
uvicorn[standard]==0.24.0
pydantic==2.5.0
python-dotenv==1.0.0
sqlalchemy==2.0.23

# Quantum
cirq==1.3.0
qualtran==0.3.1
liboqs-python==0.8.0

# Blockchain
web3==6.11.0
eth-account==0.10.0
eth-keys==0.5.0

# Development
pytest==7.4.3
pytest-asyncio==0.21.1
black==23.12.0
flake8==6.1.0
mypy==1.7.1

# Security
bandit==1.7.5
EOF
fi

pip install -r requirements.txt > /dev/null 2>&1
echo -e "${GREEN}✅ Python dependencies installed${NC}"

# Create basic agent files if they don't exist
mkdir -p backend/agents
mkdir -p backend/services
mkdir -p backend/tasks

if [ ! -f "backend/agents/__init__.py" ]; then
    touch backend/agents/__init__.py
fi

if [ ! -f "backend/agents/quantum_agent.py" ]; then
    cat > backend/agents/quantum_agent.py << 'EOF'
"""QuantumArchitectAgent - Quantum Cryptography Specialist"""
from .base_agent import BaseAgent, Task, TaskResult, TaskStatus, ExecutionMode
from datetime import datetime

class QuantumArchitectAgent(BaseAgent):
    def __init__(self):
        super().__init__(name="QuantumArchitect", agent_type="Quantum Cryptography Specialist")
    
    async def process_task(self, task: Task) -> TaskResult:
        self.current_task = task
        self.declare_mode(task.mode)
        
        # Create implementation plan
        plan = await self.create_implementation_plan(task)
        
        # Verify constraints
        constraints_ok = await self.verify_constraints()
        
        if not constraints_ok and task.mode == ExecutionMode.OPERATIONAL:
            return await self.escalate(
                "Operational mode requires approval",
                {"approve": "Proceed with task", "cancel": "Cancel task"}
            )
        
        result = TaskResult(
            task_id=task.id,
            status=TaskStatus.COMPLETE,
            mode_used=task.mode,
            implementation_plan=plan,
            output={"message": f"QuantumArchitectAgent processed: {task.objective}"},
            constraints_verified=constraints_ok,
        )
        
        self.log_task(result)
        return result
EOF
fi

if [ ! -f "backend/agents/blockchain_agent.py" ]; then
    cat > backend/agents/blockchain_agent.py << 'EOF'
"""BlockchainArchitectAgent - Smart Contract Specialist"""
from .base_agent import BaseAgent, Task, TaskResult, TaskStatus

class BlockchainArchitectAgent(BaseAgent):
    def __init__(self):
        super().__init__(name="BlockchainArchitect", agent_type="Smart Contract Specialist")
    
    async def process_task(self, task: Task) -> TaskResult:
        self.current_task = task
        self.declare_mode(task.mode)
        
        plan = await self.create_implementation_plan(task)
        constraints_ok = await self.verify_constraints()
        
        result = TaskResult(
            task_id=task.id,
            status=TaskStatus.COMPLETE,
            mode_used=task.mode,
            implementation_plan=plan,
            output={"message": f"BlockchainArchitectAgent processed: {task.objective}"},
            constraints_verified=constraints_ok,
        )
        
        self.log_task(result)
        return result
EOF
fi

if [ ! -f "backend/agents/edge_agent.py" ]; then
    cat > backend/agents/edge_agent.py << 'EOF'
"""EdgeSecurityAgent - Mobile Security Specialist"""
from .base_agent import BaseAgent, Task, TaskResult, TaskStatus

class EdgeSecurityAgent(BaseAgent):
    def __init__(self):
        super().__init__(name="EdgeSecurity", agent_type="Mobile Security Specialist")
    
    async def process_task(self, task: Task) -> TaskResult:
        self.current_task = task
        self.declare_mode(task.mode)
        
        plan = await self.create_implementation_plan(task)
        constraints_ok = await self.verify_constraints()
        
        result = TaskResult(
            task_id=task.id,
            status=TaskStatus.COMPLETE,
            mode_used=task.mode,
            implementation_plan=plan,
            output={"message": f"EdgeSecurityAgent processed: {task.objective}"},
            constraints_verified=constraints_ok,
        )
        
        self.log_task(result)
        return result
EOF
fi

if [ ! -f "backend/agents/orchestrator.py" ]; then
    cat > backend/agents/orchestrator.py << 'EOF'
"""OrchestrationAgent - Strategic Decision Maker"""
from .base_agent import BaseAgent, Task, TaskResult, TaskStatus

class OrchestrationAgent(BaseAgent):
    def __init__(self):
        super().__init__(name="Orchestrator", agent_type="Strategic Decision Maker")
    
    async def process_task(self, task: Task) -> TaskResult:
        self.current_task = task
        self.declare_mode(task.mode)
        
        plan = await self.create_implementation_plan(task)
        constraints_ok = await self.verify_constraints()
        
        result = TaskResult(
            task_id=task.id,
            status=TaskStatus.COMPLETE,
            mode_used=task.mode,
            implementation_plan=plan,
            output={"message": f"OrchestrationAgent processed: {task.objective}"},
            constraints_verified=constraints_ok,
        )
        
        self.log_task(result)
        return result
EOF
fi

# Setup Frontend
echo -e "${BLUE}⚛️  Setting up React frontend...${NC}"

if [ ! -d "frontend" ]; then
    echo "Creating Next.js project..."
    npx create-next-app@latest frontend \
        --typescript \
        --tailwind \
        --eslint \
        --app \
        --src-dir \
        --no-import-alias \
        --skip-install > /dev/null 2>&1
fi

cd frontend
npm install > /dev/null 2>&1
echo -e "${GREEN}✅ Frontend dependencies installed${NC}"
cd ..

# Create environment files
echo -e "${BLUE}⚙️  Configuring environment...${NC}"

if [ ! -f ".env" ]; then
    if [ -f ".env.example" ]; then
        cp .env.example .env
        echo -e "${YELLOW}⚠️  Created .env from .env.example - PLEASE FILL IN YOUR VALUES${NC}"
    fi
fi

# Create directories
mkdir -p agentic_flows
mkdir -p docs
mkdir -p tests/{unit,integration,e2e}
mkdir -p contracts/{contracts,test,scripts}

touch agentic_flows/scratchpad.txt
touch agentic_flows/postmortem.md

# Initialize Git (if not already)
if [ ! -d ".git" ]; then
    git init > /dev/null
    echo -e "${GREEN}✅ Initialized Git repository${NC}"
fi

# Summary
echo ""
echo "=============================================="
echo -e "${GREEN}✅ Setup Complete!${NC}"
echo "=============================================="
echo ""
echo -e "${BLUE}Next steps:${NC}"
echo ""
echo "1. Review AGENTS.md (operating manual for AI)"
echo "   $ Open AGENTS-v3-reference.html in browser"
echo ""
echo "2. Configure .env with your values"
echo "   $ nano .env"
echo ""
echo "3. Start the backend"
echo "   $ cd backend && source ../venv/bin/activate && python main.py"
echo ""
echo "4. Start the frontend (new terminal)"
echo "   $ cd frontend && npm run dev"
echo ""
echo "5. Run tests (new terminal)"
echo "   $ cd backend && pytest tests/ -v"
echo ""
echo -e "${YELLOW}Read README.md for detailed documentation${NC}"
echo ""