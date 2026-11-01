# FUZZYWIGG-AI + Web3 Agent Swarm Integration

## Executive Summary

This integration adds on-chain ephemeral agent lifecycle management to the FUZZYWIGG-AI NLTF system. Agents are "minted" when tasks require blockchain-verified execution, operate autonomously, then get "fragged" (fragmented from space-time context) upon completion—preserving archetypes for regeneration while maintaining immutable audit trails.

**Key Innovation**: The "fragged, not killed" paradigm—agents are fragmented from active execution but their archetype profiles persist on IPFS for potential regeneration. Data exists, but the agent instance is gone from the current space-time context.

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         NLTF COORDINATOR (Existing)                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │
│  │ NL Compiler  │→ │Intent Mapper │→ │Schema Gen    │→ │PromptRouter  │    │
│  └──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘    │
│                                │                                            │
└────────────────────────────────┼────────────────────────────────────────────┘
                                 │
                    ┌────────────┼────────────┐
                    │            │            │
                    ▼            ▼            ▼
            ┌───────────┐ ┌───────────┐ ┌───────────────┐
            │LLM Agents │ │ Zapier    │ │ SWARM         │ ← NEW
            │Claude/GPT │ │ Webhooks  │ │ INTEGRATION   │
            └───────────┘ └───────────┘ └───────┬───────┘
                                                │
                                                ▼
                         ┌──────────────────────────────────────┐
                         │        AgentArchetype.sol           │ ← NEW
                         │  • mintAgent()                      │
                         │  • fragAgent()                      │
                         │  • regenAgent()                     │
                         │  • Post-quantum sig storage         │
                         │  • Gas subsidy mechanism            │
                         └──────────────┬───────────────────────┘
                                        │
                    ┌───────────────────┼───────────────────┐
                    │                   │                   │
                    ▼                   ▼                   ▼
            ┌───────────────┐  ┌───────────────┐  ┌───────────────┐
            │ Permission    │  │ AutomationHub │  │   AuditLog    │
            │ Matrix        │  │ (Tasks/Pay)   │  │ (Immutable)   │
            └───────────────┘  └───────────────┘  └───────────────┘
                         EXISTING FUZZYWIGG CONTRACTS
```

## Contract: AgentArchetype.sol

### Core Functions

#### `mintAgent(bytes32 agentId, bytes32 nltfTaskId, string profileCID)`
Spawns on-chain agent instance for NLTF task execution.

```solidity
// Example: Spawn agent for portfolio analysis task
bytes32 agentId = keccak256(abi.encodePacked(taskId, archetype));
bytes32 nltfTaskId = keccak256(bytes(task.task_id));
string memory profileCID = "ipfs://QmAnalystArchetype...";

agentArchetype.mintAgent(agentId, nltfTaskId, profileCID);
// Emits: AgentMinted(agentId, nltfTaskId, profileCID, signer, timestamp)
```

#### `fragAgent(bytes32 agentId, string outcomeCID, bool success)`
Fragments agent after task completion. Agent removed from active state but archetype preserved.

```solidity
// Example: Frag agent after successful execution
string memory outcomeCID = "ipfs://QmExecutionProof...";
bool success = true;

agentArchetype.fragAgent(agentId, outcomeCID, success);
// Emits: AgentFragged(agentId, nltfTaskId, outcomeCID, success, timestamp)
// Agent no longer active, but profile still accessible for regen
```

#### `regenAgent(bytes32 oldAgentId, bytes32 newAgentId, bytes32 newNltfTaskId)`
Regenerates agent from existing archetype profile.

```solidity
// Example: Regen analyst for new task
bytes32 newAgentId = keccak256(abi.encodePacked(newTaskId, archetype));
bytes32 newNltfTaskId = keccak256(bytes(newTask.task_id));

agentArchetype.regenAgent(oldAgentId, newAgentId, newNltfTaskId);
// New agent inherits archetype from old agent
```

### Permission Matrix Integration

| Bit | Permission | Description |
|-----|------------|-------------|
| 0 | can_view_data | View sensitive data |
| 1 | can_execute_payments | Execute payments via AutomationHub |
| 8 | **can_spawn_agents** | Mint new agents (NEW) |
| 9 | **can_frag_any** | Admin: frag any agent (NEW) |

### Gas Subsidy Mechanism

Low-balance wallets receive automatic gas subsidies:

```solidity
// Threshold: 0.005 ETH (~$15)
// Subsidy: 0.001 ETH (~$3) per mint
modifier subsidized() {
    if (subsidyPool >= subsidyAmount && msg.sender.balance < subsidyThreshold) {
        subsidyPool -= subsidyAmount;
        payable(msg.sender).transfer(subsidyAmount);
        emit SubsidyGranted(msg.sender, subsidyAmount, block.timestamp);
    }
    _;
}
```

### Post-Quantum Readiness

Store signature hashes for future Falcon/Dilithium migration:

```solidity
function setPostQuantumSigHash(bytes32 agentId, bytes32 sigHash) external {
    require(msg.sender == agentSigner[agentId], "Not your agent");
    postQuantumSigHash[agentId] = sigHash;
    emit PostQuantumSigStored(agentId, sigHash, block.timestamp);
}
```

## Python Integration: swarm_integration.py

### SwarmIntegration Class

```python
from orchestrator.swarm_integration import SwarmIntegration, SwarmChain

# Initialize
swarm = SwarmIntegration(
    agent_archetype_address="0x...",
    automation_hub_address="0x...",
    wallet_address="0x...",
    chain=SwarmChain.BASE_SEPOLIA
)

# Spawn agent
handle = await swarm.spawn_agent_for_task(
    nltf_task=my_task,
    archetype_cid="ipfs://QmArchetype..."
)
print(f"Agent spawned: {handle.agent_id.hex()}")
print(f"TX: {handle.tx_hash}")

# Execute task (off-chain via LLMs/APIs)
result = execute_task(my_task)

# Frag agent
frag_result = await swarm.frag_agent_after_execution(
    agent_id=handle.agent_id,
    outcome_cid="ipfs://QmOutcome...",
    success=True
)
print(f"Agent fragged: {frag_result.tx_hash}")
```

### NLTFSwarmDispatcher

```python
from orchestrator.swarm_integration import NLTFSwarmDispatcher

dispatcher = NLTFSwarmDispatcher(swarm=swarm)

# Check if task should use swarm
if dispatcher.should_use_swarm(nltf_task):
    handle = await dispatcher.dispatch_to_swarm(
        nltf_task=nltf_task,
        archetype_cid=nltf_task.execution_plan['swarm_config']['archetype_cid']
    )
    
    # ... execute task ...
    
    result = await dispatcher.complete_swarm_task(
        agent_handle=handle,
        outcome_cid=outcome_cid,
        success=True
    )
```

## NLTF Schema v2: swarm_config

```json
{
  "execution_plan": {
    "steps": [...],
    "swarm_config": {
      "enabled": true,
      "archetype_cid": "ipfs://QmAnalystArchetype...",
      "lifecycle": "ephemeral",
      "chain": "base-sepolia",
      "subsidy_eligible": true,
      "post_quantum_enabled": false,
      "outcome_storage": "ipfs",
      "audit_level": "standard"
    }
  }
}
```

### Swarm Config Properties

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `enabled` | boolean | false | Enable on-chain agent |
| `archetype_cid` | string | "" | IPFS CID of agent profile |
| `lifecycle` | enum | ephemeral | ephemeral (frag after) or persistent |
| `chain` | enum | base-sepolia | Target blockchain |
| `subsidy_eligible` | boolean | false | Qualify for gas subsidy |
| `post_quantum_enabled` | boolean | false | Store PQ signatures |
| `outcome_storage` | enum | ipfs | Where to store proof |
| `audit_level` | enum | standard | Detail level for audit |

## Cost Model

### Base Sepolia (Testnet)
| Operation | Gas | Cost |
|-----------|-----|------|
| mintAgent | ~200k | FREE |
| fragAgent | ~150k | FREE |
| Full cycle | ~350k | FREE |

### Base Mainnet (Production)
| Operation | Gas | Est. Cost |
|-----------|-----|-----------|
| mintAgent | ~200k | ~$0.002 |
| fragAgent | ~150k | ~$0.001 |
| Full cycle | ~350k | ~$0.005 |

**Monthly estimate (200 tasks)**: ~$1.00

## Execution Flow

```
User: "Analyze my portfolio and pay water bill $120"
                    │
                    ▼
┌────────────────────────────────────────────────────────┐
│ 1. NL COMPILER                                         │
│    Entities: [analyze, portfolio, pay, $120]           │
│    Intent: FINANCIAL_ANALYSIS + PAYMENT                │
└───────────────────────┬────────────────────────────────┘
                        │
                        ▼
┌────────────────────────────────────────────────────────┐
│ 2. NLTF COORDINATOR                                    │
│    Validate nltf-schema-v2.json                        │
│    Check swarm_config.enabled = true                   │
│    Route: Step 1 → Claude, Step 2 → Contract           │
└───────────────────────┬────────────────────────────────┘
                        │
         ┌──────────────┴──────────────┐
         │                             │
         ▼                             ▼
┌─────────────────────┐    ┌──────────────────────────────┐
│ 3a. SWARM DISPATCH  │    │ 3b. CLAUDE ANALYSIS          │
│                     │    │                              │
│ swarm.spawn_agent(  │    │ Analyze portfolio positions  │
│   task, archetype)  │    │ Return JSON recommendations  │
│                     │    │                              │
│ AgentArchetype      │    │                              │
│   .mintAgent()      │    │                              │
└─────────┬───────────┘    └──────────────────────────────┘
          │                             │
          └──────────────┬──────────────┘
                         │
                         ▼
┌────────────────────────────────────────────────────────┐
│ 4. AUTOMATION HUB (Payment)                            │
│    createPaymentTask(taskId, waterUtility, 120 USDC)   │
│    executePaymentTask(taskId, auditHash)               │
│    Emit: TaskCompleted                                 │
└───────────────────────┬────────────────────────────────┘
                        │
                        ▼
┌────────────────────────────────────────────────────────┐
│ 5. SWARM CLEANUP                                       │
│                                                        │
│ swarm.frag_agent(agentId, outcomeCID, success=True)    │
│                                                        │
│ AgentArchetype.fragAgent()                             │
│   • Agent removed from active state                    │
│   • Archetype preserved for future regen               │
│   • AuditLog records AGENT_FRAGGED_SUCCESS             │
└────────────────────────────────────────────────────────┘
```

## Deployment Guide

### Prerequisites
1. PermissionMatrix deployed
2. AuditLog deployed
3. AutomationHub deployed
4. MetaMask with Base Sepolia ETH

### Deploy AgentArchetype

```bash
cd contracts

# Install dependencies
npm install

# Compile contracts
npx hardhat compile

# Deploy to Base Sepolia
npx hardhat run scripts/deploy-agent-archetype.js --network base-sepolia

# Verify on BaseScan
npx hardhat verify --network base-sepolia <AGENT_ARCHETYPE_ADDRESS>
```

### Environment Variables

```bash
# .env
WALLET_PRIVATE_KEY=your_private_key
BASE_SEPOLIA_RPC=https://sepolia.base.org
BASESCAN_API_KEY=your_basescan_api_key

# After deployment
PERMISSION_MATRIX_ADDRESS=0x...
AUDIT_LOG_ADDRESS=0x...
AUTOMATION_HUB_ADDRESS=0x...
AGENT_ARCHETYPE_ADDRESS=0x...  # NEW
```

## Testing

### Contract Tests

```bash
cd contracts
npx hardhat test test/AgentArchetype.test.ts

# Expected: 20+ tests passing
# - Initialization
# - Mint Agent
# - Frag Agent
# - Regen Agent
# - Post-Quantum
# - Gas Subsidy
# - Admin Functions
# - Full Lifecycle Integration
```

### Integration Test

```python
# test_swarm_integration.py
import asyncio
from orchestrator.swarm_integration import SwarmIntegration, SwarmChain

async def test_full_lifecycle():
    swarm = SwarmIntegration(
        agent_archetype_address="0x...",
        automation_hub_address="0x...",
        wallet_address="0x...",
        chain=SwarmChain.BASE_SEPOLIA
    )
    
    # Mock NLTF task
    class MockTask:
        task_id = "test-task-001"
    
    # Spawn
    handle = await swarm.spawn_agent_for_task(
        MockTask(),
        "ipfs://QmTestArchetype"
    )
    assert handle.status == "spawned"
    
    # Verify active
    details = swarm.get_agent_details(handle.agent_id)
    assert details["active"] == True
    
    # Frag
    result = await swarm.frag_agent_after_execution(
        handle.agent_id,
        "ipfs://QmTestOutcome",
        success=True
    )
    assert result.success == True
    
    # Verify fragged
    details = swarm.get_agent_details(handle.agent_id)
    assert details["active"] == False
    
    print("✅ Full lifecycle test passed!")

asyncio.run(test_full_lifecycle())
```

## File Structure

```
fuzzywigg-ai/
├── L0-personal-hub/
│   ├── nltf/
│   │   └── nltf-schema-v2.json         # UPDATED
│   ├── orchestrator/
│   │   ├── nltf_coordinator.py         # ENHANCED (add swarm dispatch)
│   │   └── swarm_integration.py        # NEW
│   └── connectors/                      # Existing
│
├── contracts/
│   ├── contracts/
│   │   ├── PermissionMatrix.sol        # EXISTING (add bit 8, 9)
│   │   ├── AutomationHub.sol           # EXISTING
│   │   ├── AuditLog.sol                # EXISTING
│   │   └── AgentArchetype.sol          # NEW
│   ├── test/
│   │   └── AgentArchetype.test.ts      # NEW
│   ├── scripts/
│   │   └── deploy-agent-archetype.js   # NEW
│   └── hardhat.config.js               # UPDATED
│
└── docs/
    └── swarm-integration.md            # NEW (this file)
```

## Security Considerations

1. **Permission Gating**: All agent operations require PermissionMatrix verification
2. **Signer Ownership**: Only agent signer can frag (except admins with bit 9)
3. **Reentrancy Protection**: All state-changing functions use `nonReentrant`
4. **Pausable**: Contract can be paused in emergencies
5. **Post-Quantum Ready**: Hash storage for future signature migration
6. **Audit Trail**: All operations logged to immutable AuditLog

## Future Enhancements

1. **Multi-chain Deployment**: Deploy to Solana devnet, Arbitrum
2. **NKN Integration**: Off-chain agent gossip protocol
3. **Zero-Knowledge Proofs**: Private execution verification
4. **Agent-to-Agent Communication**: Cross-chain agent coordination
5. **Dynamic Archetypes**: ML-optimized agent profiles
6. **Tokenized Incentives**: Agent performance rewards

## Support

- GitHub Issues: fuzzywigg-ai/issues
- Documentation: docs.fuzzywigg.ai
- Discord: discord.gg/fuzzywigg

---

*Built with the "dev-heavy, prod-light" philosophy: front-load complexity during development to minimize production costs and maximize reliability.*
