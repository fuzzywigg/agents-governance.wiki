"""
FastAPI Application Entry Point
Quantum-Ready, Multi-Agent Orchestration Server

This is the core orchestration layer that:
1. Manages multiple specialized agents
2. Enforces constraints from AGENTS.md
3. Coordinates quantum, blockchain, and mobile operations
4. Provides REST API for frontend & external systems
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Import agents
from agents.quantum_agent import QuantumArchitectAgent
from agents.blockchain_agent import BlockchainArchitectAgent
from agents.edge_agent import EdgeSecurityAgent
from agents.orchestrator import OrchestrationAgent

# ============================================================================
# Startup & Shutdown Events
# ============================================================================

async def init_agents():
    """Initialize all agents on startup"""
    logger.info("🚀 Initializing agents...")
    
    global agents
    agents = {
        "quantum": QuantumArchitectAgent(),
        "blockchain": BlockchainArchitectAgent(),
        "edge": EdgeSecurityAgent(),
        "orchestrator": OrchestrationAgent(),
    }
    
    logger.info(f"✅ Initialized {len(agents)} agents")

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage app lifecycle"""
    # Startup
    await init_agents()
    yield
    # Shutdown
    logger.info("🛑 Shutting down agents...")

# ============================================================================
# FastAPI Application
# ============================================================================

app = FastAPI(
    title="FUZZYWIGG Agentic API",
    description="Quantum-ready multi-agent orchestration",
    version="0.1.0",
    lifespan=lifespan
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "localhost,127.0.0.1").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================================
# Routes
# ============================================================================

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "🟢 ready",
        "service": "FUZZYWIGG Agentic API",
        "version": "0.1.0",
        "agents_initialized": len(agents) if 'agents' in globals() else 0
    }

@app.get("/health")
async def health():
    """Detailed health check"""
    return {
        "status": "healthy",
        "quantum_ready": os.getenv("ENABLE_QUANTUM_CIRCUITS") == "true",
        "blockchain_ready": os.getenv("ENABLE_BLOCKCHAIN_OPS") == "true",
        "6g_enabled": os.getenv("ENABLE_6G_HANDOVER") == "true",
    }

@app.post("/agents/{agent_name}/task")
async def submit_task(agent_name: str, task: dict):
    """
    Submit task to specific agent
    
    Request Body:
    {
        "mode": "advisory|generative|transformative|operational",
        "objective": "...",
        "context": {...}
    }
    """
    logger.info(f"📋 Task submitted to {agent_name}: {task.get('objective', '?')}")
    
    if agent_name not in agents:
        return {"error": f"Agent '{agent_name}' not found"}
    
    agent = agents[agent_name]
    result = await agent.process_task(task)
    
    return result

@app.get("/agents")
async def list_agents():
    """List all available agents"""
    return {
        "agents": [
            {
                "name": name,
                "status": "ready",
                "type": agent.__class__.__name__
            }
            for name, agent in agents.items()
        ]
    }

@app.get("/agents/{agent_name}/status")
async def agent_status(agent_name: str):
    """Get specific agent status"""
    if agent_name not in agents:
        return {"error": f"Agent '{agent_name}' not found"}
    
    agent = agents[agent_name]
    return agent.get_status()

# ============================================================================
# Entry Point
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("PORT", "8000"))
    host = os.getenv("HOST", "0.0.0.0")
    debug = os.getenv("DEBUG", "false").lower() == "true"
    
    logger.info(f"🚀 Starting server on {host}:{port} (debug={debug})")
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=debug,
        log_level=os.getenv("LOG_LEVEL", "info").lower()
    )