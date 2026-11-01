"""
Swarm Integration Module - NLTF Coordinator ↔ AgentArchetype Bridge
FUZZYWIGG-AI Web3 Agent Swarm System

This module bridges the NLTF Coordinator with the AgentArchetype smart contract,
enabling on-chain agent lifecycle management for task execution.

Architecture:
    NLTF Task → SwarmIntegration → AgentArchetype Contract
                                 → AutomationHub Contract
                                 → AuditLog Contract

Lifecycle:
    1. mintAgent() - Spawn on-chain agent for task
    2. Task execution (off-chain via LLMs/APIs)
    3. fragAgent() - Fragment agent, preserve archetype
"""

import os
import json
import asyncio
import hashlib
from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List, Tuple
from datetime import datetime
from pathlib import Path

from web3 import Web3
from web3.contract import Contract
from web3.types import TxReceipt
from eth_account import Account
from eth_account.signers.local import LocalAccount
from dotenv import load_dotenv

load_dotenv()


class AgentLifecycle(Enum):
    """Agent lifecycle states"""
    EPHEMERAL = "ephemeral"    # Frag after task completion
    PERSISTENT = "persistent"  # Keep active for multiple tasks


class SwarmChain(Enum):
    """Supported blockchain networks"""
    BASE_SEPOLIA = "base-sepolia"
    BASE_MAINNET = "base-mainnet"
    ETHEREUM_SEPOLIA = "ethereum-sepolia"
    ETHEREUM_MAINNET = "ethereum-mainnet"
    SOLANA_DEVNET = "solana-devnet"  # Future support


@dataclass
class AgentHandle:
    """Handle for spawned on-chain agent"""
    agent_id: bytes
    nltf_task_id: bytes
    archetype_cid: str
    signer: str
    chain: SwarmChain
    tx_hash: Optional[str] = None
    block_number: Optional[int] = None
    created_at: Optional[datetime] = None
    status: str = "pending"
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "agent_id": self.agent_id.hex() if isinstance(self.agent_id, bytes) else self.agent_id,
            "nltf_task_id": self.nltf_task_id.hex() if isinstance(self.nltf_task_id, bytes) else self.nltf_task_id,
            "archetype_cid": self.archetype_cid,
            "signer": self.signer,
            "chain": self.chain.value,
            "tx_hash": self.tx_hash,
            "block_number": self.block_number,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "status": self.status
        }


@dataclass
class FragResult:
    """Result of agent fragmentation"""
    agent_id: bytes
    outcome_cid: str
    success: bool
    tx_hash: Optional[str] = None
    block_number: Optional[int] = None
    fragged_at: Optional[datetime] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "agent_id": self.agent_id.hex() if isinstance(self.agent_id, bytes) else self.agent_id,
            "outcome_cid": self.outcome_cid,
            "success": self.success,
            "tx_hash": self.tx_hash,
            "block_number": self.block_number,
            "fragged_at": self.fragged_at.isoformat() if self.fragged_at else None
        }


@dataclass
class SwarmConfig:
    """Configuration for swarm execution"""
    enabled: bool = False
    archetype_cid: str = ""
    lifecycle: AgentLifecycle = AgentLifecycle.EPHEMERAL
    chain: SwarmChain = SwarmChain.BASE_SEPOLIA
    subsidy_eligible: bool = False
    post_quantum_sig: Optional[bytes] = None


# Chain configurations
CHAIN_CONFIGS = {
    SwarmChain.BASE_SEPOLIA: {
        "rpc_url": os.getenv("BASE_SEPOLIA_RPC", "https://sepolia.base.org"),
        "chain_id": 84532,
        "explorer": "https://sepolia.basescan.org",
        "gas_multiplier": 1.1
    },
    SwarmChain.BASE_MAINNET: {
        "rpc_url": os.getenv("BASE_MAINNET_RPC", "https://mainnet.base.org"),
        "chain_id": 8453,
        "explorer": "https://basescan.org",
        "gas_multiplier": 1.2
    },
    SwarmChain.ETHEREUM_SEPOLIA: {
        "rpc_url": os.getenv("ETHEREUM_SEPOLIA_RPC", "https://sepolia.infura.io/v3/"),
        "chain_id": 11155111,
        "explorer": "https://sepolia.etherscan.io",
        "gas_multiplier": 1.2
    }
}


class SwarmIntegration:
    """
    Bridge between NLTF Coordinator and AgentArchetype smart contract.
    
    Handles:
    - Agent spawning (mintAgent)
    - Agent fragmentation (fragAgent)
    - Agent regeneration (regenAgent)
    - Post-quantum signature storage
    - Gas subsidy checks
    
    Usage:
        swarm = SwarmIntegration(
            agent_archetype_address="0x...",
            automation_hub_address="0x...",
            wallet_address="0x...",
            chain=SwarmChain.BASE_SEPOLIA
        )
        
        handle = await swarm.spawn_agent_for_task(nltf_task, "ipfs://Qm...")
        # ... task executes ...
        result = await swarm.frag_agent_after_execution(handle.agent_id, "ipfs://Qm...", True)
    """
    
    def __init__(
        self,
        agent_archetype_address: str,
        automation_hub_address: str,
        wallet_address: str,
        chain: SwarmChain = SwarmChain.BASE_SEPOLIA,
        private_key: Optional[str] = None
    ):
        """
        Initialize swarm integration.
        
        Args:
            agent_archetype_address: Deployed AgentArchetype contract address
            automation_hub_address: Deployed AutomationHub contract address
            wallet_address: User's wallet address (smtp.eth identity)
            chain: Target blockchain network
            private_key: Optional private key for signing (use env var in production)
        """
        self.chain = chain
        self.chain_config = CHAIN_CONFIGS[chain]
        self.wallet_address = Web3.to_checksum_address(wallet_address)
        
        # Initialize Web3
        self.web3 = Web3(Web3.HTTPProvider(self.chain_config["rpc_url"]))
        
        # Verify connection
        if not self.web3.is_connected():
            raise ConnectionError(f"Failed to connect to {chain.value} RPC")
        
        # Load account
        self._private_key = private_key or os.getenv("WALLET_PRIVATE_KEY")
        self.account: Optional[LocalAccount] = None
        if self._private_key:
            self.account = Account.from_key(self._private_key)
        
        # Load contracts
        self.agent_archetype = self._load_contract(
            agent_archetype_address,
            "AgentArchetype"
        )
        self.automation_hub = self._load_contract(
            automation_hub_address,
            "AutomationHub"
        )
        
        # Track spawned agents
        self._active_agents: Dict[bytes, AgentHandle] = {}
    
    def _load_contract(self, address: str, contract_name: str) -> Contract:
        """Load contract with ABI from artifacts."""
        abi = self._load_abi(contract_name)
        return self.web3.eth.contract(
            address=Web3.to_checksum_address(address),
            abi=abi
        )
    
    def _load_abi(self, contract_name: str) -> List[Dict]:
        """Load contract ABI from artifacts directory."""
        # Try multiple possible locations
        possible_paths = [
            Path(__file__).parent.parent / "contracts" / "artifacts" / "contracts" / f"{contract_name}.sol" / f"{contract_name}.json",
            Path(__file__).parent.parent / "contracts" / "artifacts" / f"{contract_name}.json",
            Path(__file__).parent / "abis" / f"{contract_name}.json",
        ]
        
        for artifact_path in possible_paths:
            if artifact_path.exists():
                with open(artifact_path) as f:
                    artifact = json.load(f)
                    return artifact.get("abi", artifact)
        
        raise FileNotFoundError(
            f"Could not find ABI for {contract_name}. "
            f"Searched: {[str(p) for p in possible_paths]}"
        )
    
    def _derive_agent_id(self, task_id: str, archetype_cid: str) -> bytes:
        """Derive deterministic agent ID from task and archetype."""
        combined = f"{task_id}:{archetype_cid}"
        return Web3.keccak(text=combined)
    
    def _derive_nltf_task_id(self, task_id: str) -> bytes:
        """Convert NLTF task ID string to bytes32."""
        return Web3.keccak(text=task_id)
    
    async def spawn_agent_for_task(
        self,
        nltf_task: Any,  # NLTFTask from coordinator
        archetype_cid: str,
        wait_for_confirmation: bool = True
    ) -> AgentHandle:
        """
        Mint on-chain agent for NLTF task execution.
        
        Flow:
        1. Derive agent ID from task + archetype
        2. Build mintAgent transaction
        3. Sign and broadcast
        4. Wait for confirmation (optional)
        5. Return agent handle
        
        Args:
            nltf_task: NLTF task object with task_id
            archetype_cid: IPFS CID of agent archetype profile
            wait_for_confirmation: Whether to wait for tx confirmation
            
        Returns:
            AgentHandle with spawned agent details
        """
        task_id = nltf_task.task_id if hasattr(nltf_task, 'task_id') else str(nltf_task)
        
        agent_id = self._derive_agent_id(task_id, archetype_cid)
        nltf_task_id = self._derive_nltf_task_id(task_id)
        
        # Check if agent already exists
        is_active = self.agent_archetype.functions.isAgentActive(agent_id).call()
        if is_active:
            raise ValueError(f"Agent {agent_id.hex()} already exists and is active")
        
        # Build transaction
        tx = self.agent_archetype.functions.mintAgent(
            agent_id,
            nltf_task_id,
            archetype_cid
        ).build_transaction({
            'from': self.wallet_address,
            'nonce': self.web3.eth.get_transaction_count(self.wallet_address),
            'gas': 250000,
            'maxFeePerGas': int(self.web3.eth.gas_price * self.chain_config["gas_multiplier"]),
            'maxPriorityFeePerGas': self.web3.to_wei(0.001, 'gwei'),
            'chainId': self.chain_config["chain_id"]
        })
        
        # Create handle
        handle = AgentHandle(
            agent_id=agent_id,
            nltf_task_id=nltf_task_id,
            archetype_cid=archetype_cid,
            signer=self.wallet_address,
            chain=self.chain,
            status="pending"
        )
        
        # Sign and send if we have private key
        if self.account:
            signed_tx = self.web3.eth.account.sign_transaction(tx, self._private_key)
            tx_hash = self.web3.eth.send_raw_transaction(signed_tx.raw_transaction)
            handle.tx_hash = tx_hash.hex()
            
            if wait_for_confirmation:
                receipt = self.web3.eth.wait_for_transaction_receipt(tx_hash)
                handle.block_number = receipt["blockNumber"]
                handle.status = "spawned" if receipt["status"] == 1 else "failed"
                handle.created_at = datetime.utcnow()
        else:
            # Return unsigned tx for external signing (MetaMask, etc.)
            handle.status = "awaiting_signature"
            handle.tx_hash = None
        
        # Track active agent
        self._active_agents[agent_id] = handle
        
        return handle
    
    async def frag_agent_after_execution(
        self,
        agent_id: bytes,
        outcome_cid: str,
        success: bool,
        wait_for_confirmation: bool = True
    ) -> FragResult:
        """
        Fragment agent after task completion.
        
        Flow:
        1. Verify agent is active
        2. Build fragAgent transaction
        3. Sign and broadcast
        4. Wait for confirmation (optional)
        5. Return frag result
        
        Args:
            agent_id: Agent ID to frag
            outcome_cid: IPFS CID of execution outcome/proof
            success: Whether the task succeeded
            wait_for_confirmation: Whether to wait for tx confirmation
            
        Returns:
            FragResult with fragmentation details
        """
        # Verify agent is active
        is_active = self.agent_archetype.functions.isAgentActive(agent_id).call()
        if not is_active:
            raise ValueError(f"Agent {agent_id.hex()} is not active")
        
        # Build transaction
        tx = self.agent_archetype.functions.fragAgent(
            agent_id,
            outcome_cid,
            success
        ).build_transaction({
            'from': self.wallet_address,
            'nonce': self.web3.eth.get_transaction_count(self.wallet_address),
            'gas': 150000,
            'maxFeePerGas': int(self.web3.eth.gas_price * self.chain_config["gas_multiplier"]),
            'maxPriorityFeePerGas': self.web3.to_wei(0.001, 'gwei'),
            'chainId': self.chain_config["chain_id"]
        })
        
        result = FragResult(
            agent_id=agent_id,
            outcome_cid=outcome_cid,
            success=success
        )
        
        # Sign and send if we have private key
        if self.account:
            signed_tx = self.web3.eth.account.sign_transaction(tx, self._private_key)
            tx_hash = self.web3.eth.send_raw_transaction(signed_tx.raw_transaction)
            result.tx_hash = tx_hash.hex()
            
            if wait_for_confirmation:
                receipt = self.web3.eth.wait_for_transaction_receipt(tx_hash)
                result.block_number = receipt["blockNumber"]
                result.fragged_at = datetime.utcnow()
        
        # Remove from active tracking
        if agent_id in self._active_agents:
            del self._active_agents[agent_id]
        
        return result
    
    async def regen_agent(
        self,
        old_agent_id: bytes,
        new_nltf_task: Any,
        wait_for_confirmation: bool = True
    ) -> AgentHandle:
        """
        Regenerate agent from existing archetype.
        
        Args:
            old_agent_id: Previous agent ID with archetype
            new_nltf_task: New NLTF task for regenerated agent
            wait_for_confirmation: Whether to wait for tx confirmation
            
        Returns:
            AgentHandle for new agent
        """
        # Get archetype from old agent
        details = self.agent_archetype.functions.getAgentDetails(old_agent_id).call()
        archetype_cid = details[0]  # profile
        
        if not archetype_cid:
            raise ValueError(f"No archetype found for agent {old_agent_id.hex()}")
        
        task_id = new_nltf_task.task_id if hasattr(new_nltf_task, 'task_id') else str(new_nltf_task)
        new_agent_id = self._derive_agent_id(task_id, archetype_cid)
        new_nltf_task_id = self._derive_nltf_task_id(task_id)
        
        # Build transaction
        tx = self.agent_archetype.functions.regenAgent(
            old_agent_id,
            new_agent_id,
            new_nltf_task_id
        ).build_transaction({
            'from': self.wallet_address,
            'nonce': self.web3.eth.get_transaction_count(self.wallet_address),
            'gas': 250000,
            'maxFeePerGas': int(self.web3.eth.gas_price * self.chain_config["gas_multiplier"]),
            'maxPriorityFeePerGas': self.web3.to_wei(0.001, 'gwei'),
            'chainId': self.chain_config["chain_id"]
        })
        
        handle = AgentHandle(
            agent_id=new_agent_id,
            nltf_task_id=new_nltf_task_id,
            archetype_cid=archetype_cid,
            signer=self.wallet_address,
            chain=self.chain,
            status="pending"
        )
        
        if self.account:
            signed_tx = self.web3.eth.account.sign_transaction(tx, self._private_key)
            tx_hash = self.web3.eth.send_raw_transaction(signed_tx.raw_transaction)
            handle.tx_hash = tx_hash.hex()
            
            if wait_for_confirmation:
                receipt = self.web3.eth.wait_for_transaction_receipt(tx_hash)
                handle.block_number = receipt["blockNumber"]
                handle.status = "regenerated"
                handle.created_at = datetime.utcnow()
        
        self._active_agents[new_agent_id] = handle
        return handle
    
    async def set_post_quantum_sig(
        self,
        agent_id: bytes,
        signature: bytes
    ) -> str:
        """
        Store post-quantum signature hash for future migration.
        
        Args:
            agent_id: Agent ID
            signature: Falcon/Dilithium signature bytes
            
        Returns:
            Transaction hash
        """
        sig_hash = Web3.keccak(signature)
        
        tx = self.agent_archetype.functions.setPostQuantumSigHash(
            agent_id,
            sig_hash
        ).build_transaction({
            'from': self.wallet_address,
            'nonce': self.web3.eth.get_transaction_count(self.wallet_address),
            'gas': 100000,
            'maxFeePerGas': int(self.web3.eth.gas_price * self.chain_config["gas_multiplier"]),
            'chainId': self.chain_config["chain_id"]
        })
        
        if self.account:
            signed_tx = self.web3.eth.account.sign_transaction(tx, self._private_key)
            tx_hash = self.web3.eth.send_raw_transaction(signed_tx.raw_transaction)
            return tx_hash.hex()
        
        raise ValueError("No account configured for signing")
    
    def get_agent_details(self, agent_id: bytes) -> Dict[str, Any]:
        """Get on-chain agent details."""
        details = self.agent_archetype.functions.getAgentDetails(agent_id).call()
        return {
            "profile": details[0],
            "signer": details[1],
            "nltf_task": details[2].hex(),
            "created_at": details[3],
            "fragged_at": details[4],
            "active": details[5]
        }
    
    def get_user_stats(self, user_address: Optional[str] = None) -> Dict[str, int]:
        """Get user's agent statistics."""
        address = user_address or self.wallet_address
        stats = self.agent_archetype.functions.getUserStats(address).call()
        return {
            "minted": stats[0],
            "fragged": stats[1],
            "active_count": stats[2]
        }
    
    def check_subsidy_eligibility(self) -> Tuple[bool, int]:
        """Check if wallet qualifies for gas subsidy."""
        balance = self.web3.eth.get_balance(self.wallet_address)
        threshold = self.agent_archetype.functions.subsidyThreshold().call()
        subsidy_amount = self.agent_archetype.functions.subsidyAmount().call()
        pool_balance = self.agent_archetype.functions.subsidyPool().call()
        
        eligible = balance < threshold and pool_balance >= subsidy_amount
        return eligible, subsidy_amount if eligible else 0
    
    @property
    def active_agents(self) -> List[AgentHandle]:
        """Get list of active agent handles."""
        return list(self._active_agents.values())


class NLTFSwarmDispatcher:
    """
    NLTF Coordinator extension for swarm dispatch.
    
    Integrates with existing NLTFCoordinator to add swarm
    execution capability for tasks requiring on-chain agents.
    """
    
    def __init__(
        self,
        swarm: SwarmIntegration,
        ipfs_gateway: str = "https://ipfs.io/ipfs/"
    ):
        """
        Initialize dispatcher.
        
        Args:
            swarm: SwarmIntegration instance
            ipfs_gateway: IPFS gateway for archetype uploads
        """
        self.swarm = swarm
        self.ipfs_gateway = ipfs_gateway
    
    def should_use_swarm(self, nltf_task: Any) -> bool:
        """
        Determine if task should use on-chain swarm execution.
        
        Criteria:
        - Task has swarm_config.enabled = True
        - Task requires blockchain-verified execution
        - Task handles sensitive data requiring audit trail
        """
        if not hasattr(nltf_task, 'execution_plan'):
            return False
        
        plan = nltf_task.execution_plan
        swarm_config = plan.get('swarm_config', {})
        
        return swarm_config.get('enabled', False)
    
    async def dispatch_to_swarm(
        self,
        nltf_task: Any,
        archetype_cid: str
    ) -> AgentHandle:
        """
        Dispatch NLTF task to swarm for on-chain execution.
        
        Args:
            nltf_task: NLTF task to dispatch
            archetype_cid: IPFS CID of agent archetype
            
        Returns:
            AgentHandle for spawned agent
        """
        return await self.swarm.spawn_agent_for_task(nltf_task, archetype_cid)
    
    async def complete_swarm_task(
        self,
        agent_handle: AgentHandle,
        outcome_cid: str,
        success: bool
    ) -> FragResult:
        """
        Complete swarm task and frag agent.
        
        Args:
            agent_handle: Handle from dispatch_to_swarm
            outcome_cid: IPFS CID of execution outcome
            success: Whether task succeeded
            
        Returns:
            FragResult from agent fragmentation
        """
        return await self.swarm.frag_agent_after_execution(
            agent_handle.agent_id,
            outcome_cid,
            success
        )


# Export classes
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
