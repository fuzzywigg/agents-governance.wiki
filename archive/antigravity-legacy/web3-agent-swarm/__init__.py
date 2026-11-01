"""
FUZZYWIGG-AI Orchestrator Module
Web3 Agent Swarm Integration

Components:
- SwarmIntegration: Bridge to AgentArchetype contract
- NLTFSwarmDispatcher: NLTF task dispatcher for swarm execution
"""

from .swarm_integration import (
    SwarmIntegration,
    NLTFSwarmDispatcher,
    SwarmConfig,
    SwarmChain,
    AgentLifecycle,
    AgentHandle,
    FragResult,
    CHAIN_CONFIGS
)

__version__ = "1.0.0"
__all__ = [
    "SwarmIntegration",
    "NLTFSwarmDispatcher",
    "SwarmConfig",
    "SwarmChain",
    "AgentLifecycle",
    "AgentHandle",
    "FragResult",
    "CHAIN_CONFIGS"
]
