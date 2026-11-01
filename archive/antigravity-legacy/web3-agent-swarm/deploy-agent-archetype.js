/**
 * AgentArchetype Deployment Script
 * FUZZYWIGG-AI Web3 Agent Swarm Integration
 * 
 * Deploys AgentArchetype contract and integrates with existing
 * PermissionMatrix and AuditLog infrastructure.
 * 
 * Usage:
 *   npx hardhat run scripts/deploy-agent-archetype.js --network base-sepolia
 * 
 * Prerequisites:
 *   - PermissionMatrix deployed
 *   - AuditLog deployed
 *   - PRIVATE_KEY in .env
 *   - BASE_SEPOLIA_RPC in .env
 */

const { ethers, upgrades, network } = require("hardhat");
const fs = require("fs");
const path = require("path");

// Load existing deployment addresses
function loadDeploymentConfig() {
    const configPath = path.join(__dirname, "..", "deployments", `${network.name}.json`);
    
    if (fs.existsSync(configPath)) {
        return JSON.parse(fs.readFileSync(configPath, "utf8"));
    }
    
    // Default addresses - update with your deployed contracts
    return {
        permissionMatrix: process.env.PERMISSION_MATRIX_ADDRESS || "",
        auditLog: process.env.AUDIT_LOG_ADDRESS || "",
        automationHub: process.env.AUTOMATION_HUB_ADDRESS || ""
    };
}

// Save deployment addresses
function saveDeploymentConfig(config) {
    const deploymentsDir = path.join(__dirname, "..", "deployments");
    
    if (!fs.existsSync(deploymentsDir)) {
        fs.mkdirSync(deploymentsDir, { recursive: true });
    }
    
    const configPath = path.join(deploymentsDir, `${network.name}.json`);
    fs.writeFileSync(configPath, JSON.stringify(config, null, 2));
    
    console.log(`\n📁 Deployment config saved to: ${configPath}`);
}

async function main() {
    console.log("\n" + "=".repeat(80));
    console.log("🚀 FUZZYWIGG-AI: AGENT ARCHETYPE DEPLOYMENT");
    console.log("   Web3 Agent Swarm Integration");
    console.log("=".repeat(80));
    console.log(`\n📡 Network: ${network.name}`);
    console.log(`⏰ Timestamp: ${new Date().toISOString()}`);
    
    // Get deployer
    const [deployer] = await ethers.getSigners();
    console.log(`\n👤 Deployer: ${deployer.address}`);
    
    const balance = await ethers.provider.getBalance(deployer.address);
    console.log(`💰 Balance: ${ethers.formatEther(balance)} ETH`);
    
    if (balance < ethers.parseEther("0.01")) {
        console.warn("\n⚠️  Low balance warning! Ensure sufficient funds for deployment.");
    }
    
    // Load existing deployment config
    const existingConfig = loadDeploymentConfig();
    console.log("\n📋 Existing Deployment Config:");
    console.log(`   PermissionMatrix: ${existingConfig.permissionMatrix || "NOT DEPLOYED"}`);
    console.log(`   AuditLog: ${existingConfig.auditLog || "NOT DEPLOYED"}`);
    console.log(`   AutomationHub: ${existingConfig.automationHub || "NOT DEPLOYED"}`);
    
    // Validate prerequisites
    if (!existingConfig.permissionMatrix || !existingConfig.auditLog) {
        console.error("\n❌ Error: PermissionMatrix and AuditLog must be deployed first!");
        console.error("   Run the main deployment script first:");
        console.error("   npx hardhat run scripts/deploy.js --network " + network.name);
        process.exit(1);
    }
    
    // Deploy AgentArchetype
    console.log("\n" + "-".repeat(80));
    console.log("1️⃣  Deploying AgentArchetype (Swarm Lifecycle Management)");
    console.log("-".repeat(80));
    
    const AgentArchetypeFactory = await ethers.getContractFactory("AgentArchetype");
    
    console.log("   📝 Initializing upgradeable proxy...");
    
    const agentArchetype = await upgrades.deployProxy(
        AgentArchetypeFactory,
        [
            existingConfig.permissionMatrix,
            existingConfig.auditLog
        ],
        { 
            initializer: 'initialize',
            kind: 'uups'
        }
    );
    
    await agentArchetype.waitForDeployment();
    const agentArchetypeAddress = await agentArchetype.getAddress();
    
    console.log(`   ✅ AgentArchetype deployed: ${agentArchetypeAddress}`);
    
    // Verify deployment
    console.log("\n   🔍 Verifying deployment...");
    
    const owner = await agentArchetype.owner();
    const permMatrixAddr = await agentArchetype.permissionMatrix();
    const auditLogAddr = await agentArchetype.auditLog();
    
    console.log(`      Owner: ${owner}`);
    console.log(`      PermissionMatrix: ${permMatrixAddr}`);
    console.log(`      AuditLog: ${auditLogAddr}`);
    
    if (owner !== deployer.address) {
        console.error("   ❌ Owner mismatch!");
        process.exit(1);
    }
    
    if (permMatrixAddr.toLowerCase() !== existingConfig.permissionMatrix.toLowerCase()) {
        console.error("   ❌ PermissionMatrix address mismatch!");
        process.exit(1);
    }
    
    console.log("   ✅ Verification passed!");
    
    // Configure PermissionMatrix with new permission bit
    console.log("\n" + "-".repeat(80));
    console.log("2️⃣  Configuring PermissionMatrix (Adding Spawn Permission)");
    console.log("-".repeat(80));
    
    const permissionMatrix = await ethers.getContractAt(
        "PermissionMatrix",
        existingConfig.permissionMatrix
    );
    
    // Grant spawn permission (bit 8) to deployer
    const PERMISSION_SPAWN_AGENTS = 8;
    const hasPermission = await permissionMatrix.hasPermission(deployer.address, PERMISSION_SPAWN_AGENTS);
    
    if (!hasPermission) {
        console.log("   📝 Granting SPAWN_AGENTS permission (bit 8) to deployer...");
        const tx = await permissionMatrix.grantPermission(deployer.address, PERMISSION_SPAWN_AGENTS);
        await tx.wait();
        console.log(`   ✅ Permission granted. TX: ${tx.hash}`);
    } else {
        console.log("   ✅ Deployer already has SPAWN_AGENTS permission");
    }
    
    // Fund subsidy pool (optional)
    console.log("\n" + "-".repeat(80));
    console.log("3️⃣  Funding Subsidy Pool (Optional)");
    console.log("-".repeat(80));
    
    const subsidyAmount = ethers.parseEther("0.1"); // 0.1 ETH initial funding
    
    if (balance > subsidyAmount + ethers.parseEther("0.05")) {
        console.log(`   📝 Funding subsidy pool with ${ethers.formatEther(subsidyAmount)} ETH...`);
        const tx = await agentArchetype.fundSubsidyPool({ value: subsidyAmount });
        await tx.wait();
        
        const poolBalance = await agentArchetype.subsidyPool();
        console.log(`   ✅ Subsidy pool funded. Balance: ${ethers.formatEther(poolBalance)} ETH`);
    } else {
        console.log("   ⏭️  Skipping subsidy funding (low balance)");
    }
    
    // Update deployment config
    const updatedConfig = {
        ...existingConfig,
        agentArchetype: agentArchetypeAddress,
        deployedAt: new Date().toISOString(),
        deployer: deployer.address,
        network: network.name,
        chainId: network.config.chainId
    };
    
    saveDeploymentConfig(updatedConfig);
    
    // Print summary
    console.log("\n" + "=".repeat(80));
    console.log("📊 DEPLOYMENT SUMMARY");
    console.log("=".repeat(80));
    
    console.log("\nContract Addresses:");
    console.log("━".repeat(80));
    console.log(`PermissionMatrix:  ${existingConfig.permissionMatrix}`);
    console.log(`AuditLog:          ${existingConfig.auditLog}`);
    console.log(`AutomationHub:     ${existingConfig.automationHub}`);
    console.log(`AgentArchetype:    ${agentArchetypeAddress} (NEW)`);
    
    console.log("\nEnvironment Variables (add to .env):");
    console.log("━".repeat(80));
    console.log(`AGENT_ARCHETYPE_ADDRESS=${agentArchetypeAddress}`);
    
    console.log("\nPython Integration:");
    console.log("━".repeat(80));
    console.log(`from orchestrator.swarm_integration import SwarmIntegration, SwarmChain`);
    console.log(``);
    console.log(`swarm = SwarmIntegration(`);
    console.log(`    agent_archetype_address="${agentArchetypeAddress}",`);
    console.log(`    automation_hub_address="${existingConfig.automationHub}",`);
    console.log(`    wallet_address="${deployer.address}",`);
    console.log(`    chain=SwarmChain.${network.name.toUpperCase().replace("-", "_")}`);
    console.log(`)`);
    
    console.log("\nVerification Command:");
    console.log("━".repeat(80));
    console.log(`npx hardhat verify --network ${network.name} ${agentArchetypeAddress}`);
    
    console.log("\nTest Commands:");
    console.log("━".repeat(80));
    console.log(`npx hardhat test test/AgentArchetype.test.ts --network ${network.name}`);
    
    console.log("\n" + "=".repeat(80));
    console.log("✅ DEPLOYMENT COMPLETE!");
    console.log("=".repeat(80));
    
    return {
        agentArchetype: agentArchetypeAddress,
        ...existingConfig
    };
}

// Deployment simulation for testing
async function simulate() {
    console.log("\n🧪 SIMULATION MODE");
    console.log("   Testing deployment logic without actual transactions...\n");
    
    const [deployer] = await ethers.getSigners();
    console.log(`   Deployer: ${deployer.address}`);
    console.log(`   Network: ${network.name}`);
    
    const existingConfig = loadDeploymentConfig();
    console.log(`   PermissionMatrix: ${existingConfig.permissionMatrix || "REQUIRED"}`);
    console.log(`   AuditLog: ${existingConfig.auditLog || "REQUIRED"}`);
    
    if (!existingConfig.permissionMatrix || !existingConfig.auditLog) {
        console.log("\n   ⚠️  Prerequisites not deployed. Deploy main contracts first.");
        return;
    }
    
    console.log("\n   ✅ Simulation passed. Ready for deployment.");
}

// Export for testing
module.exports = { main, simulate };

// Run deployment
if (require.main === module) {
    main()
        .then(() => process.exit(0))
        .catch((error) => {
            console.error("\n❌ Deployment failed:");
            console.error(error);
            process.exit(1);
        });
}
