"""
Swarm Integration Test Suite
FUZZYWIGG-AI Web3 Agent Swarm

Run: pytest tests/test_swarm_integration.py -v
"""

import pytest
import asyncio
from unittest.mock import Mock, MagicMock, patch, AsyncMock
from dataclasses import dataclass
from datetime import datetime

# Import from swarm integration module
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from orchestrator.swarm_integration import (
    SwarmIntegration,
    NLTFSwarmDispatcher,
    SwarmConfig,
    SwarmChain,
    AgentLifecycle,
    AgentHandle,
    FragResult,
    CHAIN_CONFIGS
)


# ============================================
# FIXTURES
# ============================================

@pytest.fixture
def mock_web3():
    """Create mock Web3 instance."""
    with patch('orchestrator.swarm_integration.Web3') as mock:
        instance = MagicMock()
        instance.is_connected.return_value = True
        instance.eth.get_transaction_count.return_value = 0
        instance.eth.gas_price = 1000000000
        instance.eth.get_balance.return_value = 1000000000000000000  # 1 ETH
        instance.to_wei.return_value = 1000000
        mock.return_value = instance
        mock.HTTPProvider = MagicMock()
        mock.keccak = lambda text: bytes.fromhex('abcd' * 8)
        mock.to_checksum_address = lambda x: x
        yield mock


@pytest.fixture
def mock_account():
    """Create mock Account."""
    with patch('orchestrator.swarm_integration.Account') as mock:
        account = MagicMock()
        account.address = "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb"
        mock.from_key.return_value = account
        yield mock


@pytest.fixture
def swarm_config():
    """Create test swarm configuration."""
    return SwarmConfig(
        enabled=True,
        archetype_cid="ipfs://QmTestArchetype123",
        lifecycle=AgentLifecycle.EPHEMERAL,
        chain=SwarmChain.BASE_SEPOLIA,
        subsidy_eligible=False
    )


@dataclass
class MockNLTFTask:
    """Mock NLTF task for testing."""
    task_id: str = "test-task-001"
    priority: str = "high"
    action_type: str = "swarm_execution"
    natural_language: str = "Analyze portfolio"
    execution_plan: dict = None
    
    def __post_init__(self):
        if self.execution_plan is None:
            self.execution_plan = {
                "steps": [],
                "swarm_config": {
                    "enabled": True,
                    "archetype_cid": "ipfs://QmTestArchetype123",
                    "lifecycle": "ephemeral",
                    "chain": "base-sepolia"
                }
            }


# ============================================
# UNIT TESTS: SwarmConfig
# ============================================

class TestSwarmConfig:
    """Test SwarmConfig dataclass."""
    
    def test_default_values(self):
        """Test default configuration values."""
        config = SwarmConfig()
        
        assert config.enabled is False
        assert config.archetype_cid == ""
        assert config.lifecycle == AgentLifecycle.EPHEMERAL
        assert config.chain == SwarmChain.BASE_SEPOLIA
        assert config.subsidy_eligible is False
    
    def test_custom_values(self, swarm_config):
        """Test custom configuration values."""
        assert swarm_config.enabled is True
        assert swarm_config.archetype_cid == "ipfs://QmTestArchetype123"
        assert swarm_config.lifecycle == AgentLifecycle.EPHEMERAL


# ============================================
# UNIT TESTS: Chain Configurations
# ============================================

class TestChainConfigs:
    """Test chain configuration constants."""
    
    def test_base_sepolia_config(self):
        """Test Base Sepolia configuration."""
        config = CHAIN_CONFIGS[SwarmChain.BASE_SEPOLIA]
        
        assert config["chain_id"] == 84532
        assert "sepolia.base.org" in config["rpc_url"]
        assert config["gas_multiplier"] == 1.1
    
    def test_base_mainnet_config(self):
        """Test Base Mainnet configuration."""
        config = CHAIN_CONFIGS[SwarmChain.BASE_MAINNET]
        
        assert config["chain_id"] == 8453
        assert "mainnet.base.org" in config["rpc_url"]
        assert config["gas_multiplier"] == 1.2
    
    def test_all_chains_have_required_fields(self):
        """Test all chains have required configuration fields."""
        required_fields = ["rpc_url", "chain_id", "explorer", "gas_multiplier"]
        
        for chain in SwarmChain:
            if chain in CHAIN_CONFIGS:
                config = CHAIN_CONFIGS[chain]
                for field in required_fields:
                    assert field in config, f"Missing {field} in {chain.value}"


# ============================================
# UNIT TESTS: AgentHandle
# ============================================

class TestAgentHandle:
    """Test AgentHandle dataclass."""
    
    def test_to_dict(self):
        """Test serialization to dictionary."""
        handle = AgentHandle(
            agent_id=bytes.fromhex('abcd' * 8),
            nltf_task_id=bytes.fromhex('1234' * 8),
            archetype_cid="ipfs://QmTest",
            signer="0x123",
            chain=SwarmChain.BASE_SEPOLIA,
            tx_hash="0xabc",
            status="spawned"
        )
        
        result = handle.to_dict()
        
        assert result["agent_id"] == 'abcd' * 8
        assert result["archetype_cid"] == "ipfs://QmTest"
        assert result["chain"] == "base-sepolia"
        assert result["status"] == "spawned"
    
    def test_default_status(self):
        """Test default status is pending."""
        handle = AgentHandle(
            agent_id=bytes(32),
            nltf_task_id=bytes(32),
            archetype_cid="",
            signer="",
            chain=SwarmChain.BASE_SEPOLIA
        )
        
        assert handle.status == "pending"


# ============================================
# UNIT TESTS: FragResult
# ============================================

class TestFragResult:
    """Test FragResult dataclass."""
    
    def test_to_dict(self):
        """Test serialization to dictionary."""
        result = FragResult(
            agent_id=bytes.fromhex('abcd' * 8),
            outcome_cid="ipfs://QmOutcome",
            success=True,
            tx_hash="0xdef",
            fragged_at=datetime(2024, 1, 1, 12, 0, 0)
        )
        
        data = result.to_dict()
        
        assert data["success"] is True
        assert data["outcome_cid"] == "ipfs://QmOutcome"
        assert data["tx_hash"] == "0xdef"
        assert "2024-01-01" in data["fragged_at"]


# ============================================
# UNIT TESTS: NLTFSwarmDispatcher
# ============================================

class TestNLTFSwarmDispatcher:
    """Test NLTF Swarm Dispatcher."""
    
    def test_should_use_swarm_enabled(self):
        """Test detection of swarm-enabled tasks."""
        mock_swarm = MagicMock()
        dispatcher = NLTFSwarmDispatcher(swarm=mock_swarm)
        
        task = MockNLTFTask()
        
        assert dispatcher.should_use_swarm(task) is True
    
    def test_should_use_swarm_disabled(self):
        """Test detection of non-swarm tasks."""
        mock_swarm = MagicMock()
        dispatcher = NLTFSwarmDispatcher(swarm=mock_swarm)
        
        task = MockNLTFTask()
        task.execution_plan["swarm_config"]["enabled"] = False
        
        assert dispatcher.should_use_swarm(task) is False
    
    def test_should_use_swarm_no_config(self):
        """Test task without swarm config."""
        mock_swarm = MagicMock()
        dispatcher = NLTFSwarmDispatcher(swarm=mock_swarm)
        
        task = MockNLTFTask()
        task.execution_plan = {"steps": []}
        
        assert dispatcher.should_use_swarm(task) is False
    
    def test_should_use_swarm_no_plan(self):
        """Test task without execution plan."""
        mock_swarm = MagicMock()
        dispatcher = NLTFSwarmDispatcher(swarm=mock_swarm)
        
        # Task without execution_plan attribute
        task = object()
        
        assert dispatcher.should_use_swarm(task) is False


# ============================================
# INTEGRATION TESTS (Mocked)
# ============================================

class TestSwarmIntegrationMocked:
    """Integration tests with mocked blockchain."""
    
    @pytest.mark.asyncio
    async def test_spawn_agent_lifecycle(self):
        """Test full spawn → frag lifecycle."""
        # Create mocks
        mock_contract = MagicMock()
        mock_contract.functions.isAgentActive.return_value.call.return_value = False
        mock_contract.functions.mintAgent.return_value.build_transaction.return_value = {
            'gas': 200000,
            'nonce': 0
        }
        mock_contract.functions.fragAgent.return_value.build_transaction.return_value = {
            'gas': 150000,
            'nonce': 1
        }
        
        with patch('orchestrator.swarm_integration.Web3') as mock_web3_class:
            # Setup Web3 mock
            mock_web3 = MagicMock()
            mock_web3.is_connected.return_value = True
            mock_web3.eth.get_transaction_count.return_value = 0
            mock_web3.eth.gas_price = 1000000000
            mock_web3.eth.contract.return_value = mock_contract
            mock_web3.to_wei.return_value = 1000000
            mock_web3_class.return_value = mock_web3
            mock_web3_class.HTTPProvider = MagicMock()
            mock_web3_class.keccak = lambda text: bytes.fromhex('ab' * 32)
            mock_web3_class.to_checksum_address = lambda x: x
            
            with patch.object(SwarmIntegration, '_load_abi', return_value=[]):
                swarm = SwarmIntegration(
                    agent_archetype_address="0x1234567890123456789012345678901234567890",
                    automation_hub_address="0x0987654321098765432109876543210987654321",
                    wallet_address="0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
                    chain=SwarmChain.BASE_SEPOLIA
                )
                
                # Spawn agent (without signing - no private key)
                task = MockNLTFTask()
                handle = await swarm.spawn_agent_for_task(
                    task,
                    "ipfs://QmTestArchetype"
                )
                
                assert handle.status == "awaiting_signature"
                assert handle.archetype_cid == "ipfs://QmTestArchetype"


# ============================================
# ENUM TESTS
# ============================================

class TestEnums:
    """Test enum definitions."""
    
    def test_agent_lifecycle_values(self):
        """Test AgentLifecycle enum values."""
        assert AgentLifecycle.EPHEMERAL.value == "ephemeral"
        assert AgentLifecycle.PERSISTENT.value == "persistent"
    
    def test_swarm_chain_values(self):
        """Test SwarmChain enum values."""
        assert SwarmChain.BASE_SEPOLIA.value == "base-sepolia"
        assert SwarmChain.BASE_MAINNET.value == "base-mainnet"
        assert SwarmChain.ETHEREUM_SEPOLIA.value == "ethereum-sepolia"


# ============================================
# RUN TESTS
# ============================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
