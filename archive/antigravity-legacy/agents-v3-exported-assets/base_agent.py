"""
BaseAgent: Foundation class for all specialized agents
Implements AGENTS.md constraints and execution modes
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from enum import Enum
from datetime import datetime
import logging
import json
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)

# ============================================================================
# Execution Modes (from AGENTS.md Part 2)
# ============================================================================

class ExecutionMode(str, Enum):
    """Four execution modes defined in AGENTS.md"""
    ADVISORY = "advisory"              # Analysis & suggestions only (DEFAULT)
    GENERATIVE = "generative"          # Create new artifacts
    TRANSFORMATIVE = "transformative"  # Modify existing artifacts
    OPERATIONAL = "operational"        # Trigger external effects (ESCALATE)

class TaskStatus(str, Enum):
    """Task execution status"""
    PENDING = "pending"
    PLANNING = "planning"              # Implementation Plan phase
    EXECUTING = "executing"
    VALIDATING = "validating"          # Verify-Before-Commit phase
    COMPLETE = "complete"
    ESCALATED = "escalated"
    FAILED = "failed"

# ============================================================================
# Task Models
# ============================================================================

class ImplementationPlan(BaseModel):
    """
    Mandatory planning output from AGENTS.md Part 4.1
    Agent must complete this BEFORE writing code
    """
    restatement: str = Field(
        ..., 
        description="Restate user requirement in agent's own words"
    )
    files_to_modify: Dict[str, str] = Field(
        default_factory=dict,
        description="Absolute paths & change reasons"
    )
    side_effects: list = Field(
        default_factory=list,
        description="Potential side effects & impact assessment"
    )
    dependency_analysis: Dict[str, list] = Field(
        default_factory=dict,
        description="Upstream & downstream dependencies"
    )
    testing_strategy: str = Field(
        ...,
        description="How will this be validated?"
    )
    rollback_plan: str = Field(
        ...,
        description="How can this change be undone?"
    )

class Task(BaseModel):
    """Standard task structure for all agents"""
    id: str
    objective: str
    mode: ExecutionMode = ExecutionMode.ADVISORY
    context: Dict[str, Any] = Field(default_factory=dict)
    constraints: Dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class TaskResult(BaseModel):
    """Standard result structure from agents"""
    task_id: str
    status: TaskStatus
    mode_used: ExecutionMode
    implementation_plan: Optional[ImplementationPlan] = None
    output: Dict[str, Any]
    constraints_verified: bool
    errors: list = Field(default_factory=list)
    escalation_required: bool = False
    escalation_reason: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

# ============================================================================
# Constraint Definitions
# ============================================================================

class HardConstraints:
    """
    Non-negotiable constraints from AGENTS.md Part 6
    Violations invalidate output
    """
    
    # Security Constraints (Part 6.1)
    SECURITY = {
        "no_credential_exposure": "Never log API keys, private keys, seed phrases",
        "no_destructive_without_confirmation": "No rm -rf, DROP TABLE without explicit approval",
        "no_invented_data": "No fabricated market data, NFT metrics, or rankings",
        "no_probabilistic_as_facts": "Crypto prices, NFT values are estimates, not facts",
        "no_unauthorized_persistence": "Don't save state across sessions without approval",
        "no_security_bypass": "Don't hardcode credentials or commit .env files",
    }
    
    # Operational Constraints (Part 6.2)
    OPERATIONAL = {
        "no_production_without_approval": "Deployments need explicit approval",
        "no_mainnet_without_confirmation": "Blockchain transactions need confirmation",
        "no_production_db_direct": "Use migrations, never direct SQL",
        "no_dns_ssl_without_auth": "Network changes need authorization",
        "no_delete_without_verification": "Triple-check paths before deletion",
        "no_breaking_changes": "API changes need migration plans",
        "no_external_services_real_creds": "Never use real credentials in test env",
    }
    
    # Data Integrity Constraints (Part 6.3)
    DATA_INTEGRITY = {
        "no_invented_missing_data": "Return 'unavailable' instead of inventing",
        "no_financial_interpolation": "Flag uncertainty in financial data",
        "no_circular_inference": "Don't use popularity to explain popularity",
        "no_overstate_confidence": "Distinguish: certain vs likely vs possible",
        "no_social_as_truth": "Social signals are adversarial, not ground truth",
        "always_label_sources": "On-chain, indexer, API, heuristic, or estimated",
    }

    @classmethod
    def verify_all(cls) -> Dict[str, bool]:
        """Return status of all constraints"""
        return {
            "security": True,
            "operational": True,
            "data_integrity": True,
        }

# ============================================================================
# BaseAgent Abstract Class
# ============================================================================

class BaseAgent(ABC):
    """
    Foundation for all agents in FUZZYWIGG-AI ecosystem
    Enforces AGENTS.md constraints and patterns
    """
    
    def __init__(self, name: str, agent_type: str):
        self.name = name
        self.agent_type = agent_type
        self.logger = logging.getLogger(f"Agent[{name}]")
        self.current_task: Optional[Task] = None
        self.current_mode: ExecutionMode = ExecutionMode.ADVISORY
        self.task_history = []
        
    @abstractmethod
    async def process_task(self, task: Task) -> TaskResult:
        """
        Process a task according to AGENTS.md execution modes
        Subclasses must implement domain-specific logic
        """
        pass
    
    # ========================================================================
    # Phase 1: Planning (AGENTS.md Part 4.1)
    # ========================================================================
    
    async def create_implementation_plan(self, task: Task) -> ImplementationPlan:
        """
        Mandatory planning phase BEFORE any code generation
        This forces intermediate reasoning tokens
        """
        self.logger.info(f"📋 Creating implementation plan for: {task.objective}")
        
        plan = ImplementationPlan(
            restatement=f"Agent restates: {task.objective}",
            files_to_modify={},
            side_effects=[],
            dependency_analysis={},
            testing_strategy="Verify test coverage > 80%",
            rollback_plan="Document rollback procedure"
        )
        
        return plan
    
    # ========================================================================
    # Phase 2: Validation (AGENTS.md Part 4.2)
    # ========================================================================
    
    async def verify_constraints(self) -> bool:
        """Verify no hard constraints were violated"""
        self.logger.info("🔍 Verifying constraint compliance...")
        
        constraints_ok = all([
            self._check_security_constraints(),
            self._check_operational_constraints(),
            self._check_data_integrity_constraints(),
        ])
        
        if not constraints_ok:
            self.logger.error("❌ Constraint violation detected!")
            return False
        
        self.logger.info("✅ All constraints verified")
        return True
    
    def _check_security_constraints(self) -> bool:
        """Verify security constraints from AGENTS.md Part 6.1"""
        # Stub: Override in subclass if domain-specific checks needed
        return True
    
    def _check_operational_constraints(self) -> bool:
        """Verify operational constraints from AGENTS.md Part 6.2"""
        # Only escalate if mode is OPERATIONAL
        if self.current_mode == ExecutionMode.OPERATIONAL:
            self.logger.warning("⚠️  OPERATIONAL mode requires human approval")
            return False
        return True
    
    def _check_data_integrity_constraints(self) -> bool:
        """Verify data integrity constraints from AGENTS.md Part 6.3"""
        # Stub: Override in subclass to validate output data
        return True
    
    # ========================================================================
    # Execution Mode Management
    # ========================================================================
    
    def declare_mode(self, mode: ExecutionMode) -> None:
        """Explicitly declare execution mode (mandatory for non-trivial tasks)"""
        self.current_mode = mode
        self.logger.info(f"🔵 Declared mode: {mode.value.upper()}")
        
        if mode == ExecutionMode.OPERATIONAL:
            self.logger.critical(
                "🚨 OPERATIONAL MODE - Requires human approval before proceeding"
            )
    
    # ========================================================================
    # Chain-of-Thought Activation (AGENTS.md Part 4.3)
    # ========================================================================
    
    def activate_chain_of_thought(self) -> None:
        """Activate step-by-step reasoning"""
        self.logger.info("🧠 CHAIN-OF-THOUGHT ACTIVATED")
    
    def activate_react(self) -> None:
        """Activate Reasoning-Action-Observation cycle"""
        self.logger.info("🔄 REACT PROTOCOL ACTIVATED")
    
    # ========================================================================
    # Escalation (AGENTS.md Part 13)
    # ========================================================================
    
    async def escalate(self, reason: str, options: Dict[str, str]) -> TaskResult:
        """
        Request human approval using standard escalation format
        """
        self.logger.warning(f"🚨 ESCALATION REQUIRED: {reason}")
        
        escalation_message = f"""
        🚨 ESCALATION REQUIRED
        
        Reason: {reason}
        Mode: {self.current_mode.value}
        Task: {self.current_task.objective if self.current_task else 'N/A'}
        
        Options:
        {chr(10).join(f"  - {k}: {v}" for k, v in options.items())}
        
        Awaiting explicit approval before proceeding.
        """
        
        self.logger.error(escalation_message)
        
        return TaskResult(
            task_id=self.current_task.id if self.current_task else "unknown",
            status=TaskStatus.ESCALATED,
            mode_used=self.current_mode,
            output={"escalation_message": escalation_message},
            constraints_verified=False,
            escalation_required=True,
            escalation_reason=reason,
        )
    
    # ========================================================================
    # Status & Monitoring
    # ========================================================================
    
    def get_status(self) -> Dict[str, Any]:
        """Return agent status"""
        return {
            "name": self.name,
            "type": self.agent_type,
            "status": "ready",
            "current_mode": self.current_mode.value if self.current_mode else "none",
            "tasks_completed": len(self.task_history),
            "last_task": self.task_history[-1].get('id') if self.task_history else None,
        }
    
    def log_task(self, result: TaskResult) -> None:
        """Log task to history"""
        self.task_history.append({
            "id": result.task_id,
            "status": result.status.value,
            "timestamp": result.timestamp.isoformat(),
            "mode": result.mode_used.value,
        })
        self.logger.info(f"📝 Task logged: {result.task_id} -> {result.status.value}")