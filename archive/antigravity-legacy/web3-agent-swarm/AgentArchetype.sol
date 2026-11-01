// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts-upgradeable/proxy/utils/Initializable.sol";
import "@openzeppelin/contracts-upgradeable/security/ReentrancyGuardUpgradeable.sol";
import "@openzeppelin/contracts-upgradeable/security/PausableUpgradeable.sol";

/**
 * @title AgentArchetype
 * @notice Ephemeral agent lifecycle management for NLTF swarm execution
 * @dev Integrates with PermissionMatrix and AuditLog from FUZZYWIGG-AI
 * 
 * Architecture:
 * - Agents are "minted" when NLTF tasks require on-chain execution
 * - Agents are "fragged" (fragmented) after task completion
 * - Archetype profiles persist on IPFS for potential regeneration
 * - Full audit trail via AuditLog integration
 * 
 * Lifecycle: mint → execute → frag (not "kill" - just fragmented from space-time)
 * 
 * Post-Quantum Ready:
 * - Stores hash placeholders for future Falcon/Dilithium signature migration
 * - Hybrid signing: ECDSA now, post-quantum later
 */
contract AgentArchetype is Initializable, ReentrancyGuardUpgradeable, PausableUpgradeable {
    
    // ============================================
    // INTERFACES
    // ============================================
    
    /// @notice PermissionMatrix interface for access control
    interface IPermissionMatrix {
        function hasPermission(address user, uint8 permissionBit) external view returns (bool);
    }
    
    /// @notice AuditLog interface for immutable event logging
    interface IAuditLog {
        function logAction(address user, string calldata actionType, bytes calldata data) external;
    }

    // ============================================
    // STATE VARIABLES
    // ============================================
    
    /// @notice PermissionMatrix contract reference
    IPermissionMatrix public permissionMatrix;
    
    /// @notice AuditLog contract reference
    IAuditLog public auditLog;
    
    /// @notice Contract owner (smtp.eth identity)
    address public owner;
    
    /// @notice Active agent status
    mapping(bytes32 => bool) public activeAgents;
    
    /// @notice Agent archetype profiles (IPFS CID)
    mapping(bytes32 => string) public agentProfiles;
    
    /// @notice Agent signer (who minted)
    mapping(bytes32 => address) public agentSigner;
    
    /// @notice Linked NLTF task ID in AutomationHub
    mapping(bytes32 => bytes32) public linkedNLTFTask;
    
    /// @notice Agent creation timestamp
    mapping(bytes32 => uint256) public agentCreatedAt;
    
    /// @notice Agent frag timestamp (0 if still active)
    mapping(bytes32 => uint256) public agentFraggedAt;
    
    /// @notice Outcome CID after frag
    mapping(bytes32 => string) public agentOutcome;
    
    /// @notice Post-quantum signature hash (for future migration)
    mapping(bytes32 => bytes32) public postQuantumSigHash;
    
    /// @notice User's spawned agents
    mapping(address => bytes32[]) public userAgents;
    
    /// @notice Total agents minted by user
    mapping(address => uint256) public totalAgentsMinted;
    
    /// @notice Total agents fragged by user
    mapping(address => uint256) public totalAgentsFragged;
    
    /// @notice Gas subsidy pool balance
    uint256 public subsidyPool;
    
    /// @notice Minimum balance to qualify for subsidy
    uint256 public subsidyThreshold;
    
    /// @notice Subsidy amount per mint
    uint256 public subsidyAmount;

    // ============================================
    // PERMISSION BITS (matches PermissionMatrix)
    // ============================================
    
    uint8 public constant PERMISSION_SPAWN_AGENTS = 8;
    uint8 public constant PERMISSION_FRAG_ANY = 9;
    uint8 public constant PERMISSION_ADMIN = 7;

    // ============================================
    // EVENTS
    // ============================================
    
    event AgentMinted(
        bytes32 indexed agentId,
        bytes32 indexed nltfTaskId,
        string profileCID,
        address indexed signer,
        uint256 timestamp
    );
    
    event AgentFragged(
        bytes32 indexed agentId,
        bytes32 indexed nltfTaskId,
        string outcomeCID,
        bool success,
        uint256 timestamp
    );
    
    event AgentRegenerated(
        bytes32 indexed oldAgentId,
        bytes32 indexed newAgentId,
        address indexed signer,
        uint256 timestamp
    );
    
    event PostQuantumSigStored(
        bytes32 indexed agentId,
        bytes32 sigHash,
        uint256 timestamp
    );
    
    event SubsidyGranted(
        address indexed recipient,
        uint256 amount,
        uint256 timestamp
    );
    
    event SubsidyPoolFunded(
        address indexed funder,
        uint256 amount,
        uint256 newBalance
    );

    // ============================================
    // MODIFIERS
    // ============================================
    
    modifier onlyOwner() {
        require(msg.sender == owner, "AgentArchetype: Not owner");
        _;
    }
    
    modifier onlyWithPermission(uint8 permissionBit) {
        require(
            permissionMatrix.hasPermission(msg.sender, permissionBit),
            "AgentArchetype: Permission denied"
        );
        _;
    }
    
    modifier subsidized() {
        // Auto-drip gas subsidy for low-balance wallets
        if (
            subsidyPool >= subsidyAmount &&
            msg.sender.balance < subsidyThreshold
        ) {
            subsidyPool -= subsidyAmount;
            payable(msg.sender).transfer(subsidyAmount);
            emit SubsidyGranted(msg.sender, subsidyAmount, block.timestamp);
        }
        _;
    }

    // ============================================
    // INITIALIZATION
    // ============================================
    
    /// @custom:oz-upgrades-unsafe-allow constructor
    constructor() {
        _disableInitializers();
    }
    
    /**
     * @notice Initialize the contract
     * @param _permissionMatrix Address of PermissionMatrix contract
     * @param _auditLog Address of AuditLog contract
     */
    function initialize(
        address _permissionMatrix,
        address _auditLog
    ) public initializer {
        __ReentrancyGuard_init();
        __Pausable_init();
        
        require(_permissionMatrix != address(0), "AgentArchetype: Invalid PermissionMatrix");
        require(_auditLog != address(0), "AgentArchetype: Invalid AuditLog");
        
        permissionMatrix = IPermissionMatrix(_permissionMatrix);
        auditLog = IAuditLog(_auditLog);
        owner = msg.sender;
        
        // Default subsidy config
        subsidyThreshold = 0.005 ether;  // ~$15 worth
        subsidyAmount = 0.001 ether;     // ~$3 per mint
    }

    // ============================================
    // CORE LIFECYCLE FUNCTIONS
    // ============================================
    
    /**
     * @notice Mint ephemeral agent for NLTF task execution
     * @param agentId Unique agent identifier (keccak256 of task + archetype)
     * @param nltfTaskId Linked NLTF task in AutomationHub
     * @param profileCID IPFS CID of agent archetype profile
     */
    function mintAgent(
        bytes32 agentId,
        bytes32 nltfTaskId,
        string calldata profileCID
    ) external 
      nonReentrant 
      whenNotPaused 
      onlyWithPermission(PERMISSION_SPAWN_AGENTS)
      subsidized
    {
        require(!activeAgents[agentId], "AgentArchetype: Agent exists");
        require(bytes(profileCID).length > 0, "AgentArchetype: Empty profile CID");
        
        // Activate agent
        activeAgents[agentId] = true;
        agentProfiles[agentId] = profileCID;
        agentSigner[agentId] = msg.sender;
        linkedNLTFTask[agentId] = nltfTaskId;
        agentCreatedAt[agentId] = block.timestamp;
        
        // Track user agents
        userAgents[msg.sender].push(agentId);
        totalAgentsMinted[msg.sender]++;
        
        // Log to AuditLog
        auditLog.logAction(
            msg.sender,
            "AGENT_MINTED",
            abi.encode(agentId, nltfTaskId, profileCID, block.timestamp)
        );
        
        emit AgentMinted(agentId, nltfTaskId, profileCID, msg.sender, block.timestamp);
    }
    
    /**
     * @notice Fragment agent after task completion
     * @dev Agent is removed from active state but archetype preserved
     * @param agentId Agent to frag
     * @param outcomeCID IPFS CID of execution outcome/proof
     * @param success Whether the task succeeded
     */
    function fragAgent(
        bytes32 agentId,
        string calldata outcomeCID,
        bool success
    ) external nonReentrant whenNotPaused {
        require(
            msg.sender == agentSigner[agentId] || 
            permissionMatrix.hasPermission(msg.sender, PERMISSION_FRAG_ANY),
            "AgentArchetype: Not authorized to frag"
        );
        require(activeAgents[agentId], "AgentArchetype: Already fragged");
        
        bytes32 nltfTaskId = linkedNLTFTask[agentId];
        
        // Frag agent (remove from active, preserve archetype)
        activeAgents[agentId] = false;
        agentFraggedAt[agentId] = block.timestamp;
        agentOutcome[agentId] = outcomeCID;
        
        // Track stats
        totalAgentsFragged[msg.sender]++;
        
        // Log to AuditLog
        string memory actionType = success ? "AGENT_FRAGGED_SUCCESS" : "AGENT_FRAGGED_FAILED";
        auditLog.logAction(
            msg.sender,
            actionType,
            abi.encode(agentId, nltfTaskId, outcomeCID, block.timestamp)
        );
        
        emit AgentFragged(agentId, nltfTaskId, outcomeCID, success, block.timestamp);
    }
    
    /**
     * @notice Regenerate agent from existing archetype
     * @dev Creates new agent using stored profile CID
     * @param oldAgentId Previous agent ID to regenerate from
     * @param newAgentId New agent ID
     * @param newNltfTaskId New NLTF task ID
     */
    function regenAgent(
        bytes32 oldAgentId,
        bytes32 newAgentId,
        bytes32 newNltfTaskId
    ) external 
      nonReentrant 
      whenNotPaused 
      onlyWithPermission(PERMISSION_SPAWN_AGENTS)
      subsidized
    {
        require(!activeAgents[newAgentId], "AgentArchetype: New agent exists");
        require(bytes(agentProfiles[oldAgentId]).length > 0, "AgentArchetype: No archetype to regen");
        require(
            msg.sender == agentSigner[oldAgentId],
            "AgentArchetype: Can only regen your own agents"
        );
        
        string memory profileCID = agentProfiles[oldAgentId];
        
        // Mint new agent with same archetype
        activeAgents[newAgentId] = true;
        agentProfiles[newAgentId] = profileCID;
        agentSigner[newAgentId] = msg.sender;
        linkedNLTFTask[newAgentId] = newNltfTaskId;
        agentCreatedAt[newAgentId] = block.timestamp;
        
        userAgents[msg.sender].push(newAgentId);
        totalAgentsMinted[msg.sender]++;
        
        auditLog.logAction(
            msg.sender,
            "AGENT_REGENERATED",
            abi.encode(oldAgentId, newAgentId, newNltfTaskId, block.timestamp)
        );
        
        emit AgentRegenerated(oldAgentId, newAgentId, msg.sender, block.timestamp);
    }

    // ============================================
    // POST-QUANTUM FUNCTIONS
    // ============================================
    
    /**
     * @notice Store post-quantum signature hash for future migration
     * @dev Hybrid approach: ECDSA now, store PQ hash for later
     * @param agentId Agent ID
     * @param sigHash Keccak256 of Falcon/Dilithium signature
     */
    function setPostQuantumSigHash(
        bytes32 agentId,
        bytes32 sigHash
    ) external {
        require(
            msg.sender == agentSigner[agentId],
            "AgentArchetype: Not your agent"
        );
        require(activeAgents[agentId], "AgentArchetype: Agent not active");
        
        postQuantumSigHash[agentId] = sigHash;
        
        emit PostQuantumSigStored(agentId, sigHash, block.timestamp);
    }
    
    /**
     * @notice Verify post-quantum signature hash (placeholder)
     * @dev Will be upgraded when EVM supports PQ crypto natively
     * @param agentId Agent ID
     * @param claimedSigHash Hash to verify
     * @return valid Whether hash matches stored value
     */
    function verifyPostQuantumSig(
        bytes32 agentId,
        bytes32 claimedSigHash
    ) external view returns (bool valid) {
        return postQuantumSigHash[agentId] == claimedSigHash;
    }

    // ============================================
    // SUBSIDY FUNCTIONS
    // ============================================
    
    /**
     * @notice Fund the gas subsidy pool
     * @dev Anyone can contribute to help low-balance users
     */
    function fundSubsidyPool() external payable {
        require(msg.value > 0, "AgentArchetype: Zero value");
        subsidyPool += msg.value;
        
        emit SubsidyPoolFunded(msg.sender, msg.value, subsidyPool);
    }
    
    /**
     * @notice Update subsidy configuration
     * @param _threshold New balance threshold
     * @param _amount New subsidy amount per mint
     */
    function updateSubsidyConfig(
        uint256 _threshold,
        uint256 _amount
    ) external onlyOwner {
        subsidyThreshold = _threshold;
        subsidyAmount = _amount;
    }
    
    /**
     * @notice Withdraw excess subsidy funds (emergency)
     * @param amount Amount to withdraw
     */
    function withdrawSubsidy(uint256 amount) external onlyOwner {
        require(amount <= subsidyPool, "AgentArchetype: Insufficient pool");
        subsidyPool -= amount;
        payable(owner).transfer(amount);
    }

    // ============================================
    // VIEW FUNCTIONS
    // ============================================
    
    /**
     * @notice Check if agent is currently active
     * @param agentId Agent ID
     * @return active Whether agent is active
     */
    function isAgentActive(bytes32 agentId) external view returns (bool active) {
        return activeAgents[agentId];
    }
    
    /**
     * @notice Get agent details
     * @param agentId Agent ID
     * @return profile IPFS CID of archetype
     * @return signer Address that minted
     * @return nltfTask Linked NLTF task
     * @return createdAt Creation timestamp
     * @return fraggedAt Frag timestamp (0 if active)
     * @return active Whether agent is active
     */
    function getAgentDetails(bytes32 agentId) external view returns (
        string memory profile,
        address signer,
        bytes32 nltfTask,
        uint256 createdAt,
        uint256 fraggedAt,
        bool active
    ) {
        return (
            agentProfiles[agentId],
            agentSigner[agentId],
            linkedNLTFTask[agentId],
            agentCreatedAt[agentId],
            agentFraggedAt[agentId],
            activeAgents[agentId]
        );
    }
    
    /**
     * @notice Get all agents for a user
     * @param user User address
     * @return agents Array of agent IDs
     */
    function getUserAgents(address user) external view returns (bytes32[] memory agents) {
        return userAgents[user];
    }
    
    /**
     * @notice Get user statistics
     * @param user User address
     * @return minted Total agents minted
     * @return fragged Total agents fragged
     * @return activeCount Current active agents
     */
    function getUserStats(address user) external view returns (
        uint256 minted,
        uint256 fragged,
        uint256 activeCount
    ) {
        minted = totalAgentsMinted[user];
        fragged = totalAgentsFragged[user];
        
        bytes32[] memory agents = userAgents[user];
        for (uint256 i = 0; i < agents.length; i++) {
            if (activeAgents[agents[i]]) {
                activeCount++;
            }
        }
    }

    // ============================================
    // ADMIN FUNCTIONS
    // ============================================
    
    /**
     * @notice Pause contract (emergency)
     */
    function pause() external onlyOwner {
        _pause();
    }
    
    /**
     * @notice Unpause contract
     */
    function unpause() external onlyOwner {
        _unpause();
    }
    
    /**
     * @notice Update PermissionMatrix address
     * @param _permissionMatrix New address
     */
    function setPermissionMatrix(address _permissionMatrix) external onlyOwner {
        require(_permissionMatrix != address(0), "AgentArchetype: Invalid address");
        permissionMatrix = IPermissionMatrix(_permissionMatrix);
    }
    
    /**
     * @notice Update AuditLog address
     * @param _auditLog New address
     */
    function setAuditLog(address _auditLog) external onlyOwner {
        require(_auditLog != address(0), "AgentArchetype: Invalid address");
        auditLog = IAuditLog(_auditLog);
    }
    
    /**
     * @notice Transfer ownership
     * @param newOwner New owner address
     */
    function transferOwnership(address newOwner) external onlyOwner {
        require(newOwner != address(0), "AgentArchetype: Invalid owner");
        owner = newOwner;
    }
    
    /**
     * @notice Receive ETH for subsidy pool
     */
    receive() external payable {
        subsidyPool += msg.value;
        emit SubsidyPoolFunded(msg.sender, msg.value, subsidyPool);
    }
}
