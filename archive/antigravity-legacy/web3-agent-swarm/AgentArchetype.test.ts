/**
 * AgentArchetype Contract Test Suite
 * FUZZYWIGG-AI Web3 Agent Swarm Integration
 * 
 * Tests for:
 * - Agent lifecycle (mint, frag, regen)
 * - Permission-based access control
 * - Post-quantum signature storage
 * - Gas subsidy mechanism
 * - AuditLog integration
 */

import { expect } from "chai";
import { ethers, upgrades } from "hardhat";
import { AgentArchetype, PermissionMatrix, AuditLog } from "../typechain-types";
import { SignerWithAddress } from "@nomicfoundation/hardhat-ethers/signers";

describe("AgentArchetype - Swarm Integration", function () {
    let agentArchetype: AgentArchetype;
    let permissionMatrix: PermissionMatrix;
    let auditLog: AuditLog;
    let owner: SignerWithAddress;
    let user1: SignerWithAddress;
    let user2: SignerWithAddress;
    let lowBalanceUser: SignerWithAddress;

    // Permission bits
    const PERMISSION_SPAWN_AGENTS = 8;
    const PERMISSION_FRAG_ANY = 9;
    const PERMISSION_ADMIN = 7;

    // Test data
    const testProfileCID = "ipfs://QmTestArchetypeProfile123456789";
    const testOutcomeCID = "ipfs://QmTestOutcome987654321";

    beforeEach(async function () {
        [owner, user1, user2, lowBalanceUser] = await ethers.getSigners();

        // Deploy PermissionMatrix (mock or real)
        const PermissionMatrixFactory = await ethers.getContractFactory("PermissionMatrix");
        permissionMatrix = (await upgrades.deployProxy(
            PermissionMatrixFactory,
            [],
            { initializer: 'initialize' }
        )) as unknown as PermissionMatrix;
        await permissionMatrix.waitForDeployment();

        // Deploy AuditLog (mock or real)
        const AuditLogFactory = await ethers.getContractFactory("AuditLog");
        auditLog = (await upgrades.deployProxy(
            AuditLogFactory,
            [await permissionMatrix.getAddress()],
            { initializer: 'initialize' }
        )) as unknown as AuditLog;
        await auditLog.waitForDeployment();

        // Deploy AgentArchetype
        const AgentArchetypeFactory = await ethers.getContractFactory("AgentArchetype");
        agentArchetype = (await upgrades.deployProxy(
            AgentArchetypeFactory,
            [
                await permissionMatrix.getAddress(),
                await auditLog.getAddress()
            ],
            { initializer: 'initialize' }
        )) as unknown as AgentArchetype;
        await agentArchetype.waitForDeployment();

        // Grant spawn permission to user1
        await permissionMatrix.grantPermission(user1.address, PERMISSION_SPAWN_AGENTS);
        
        // Grant admin frag permission to owner
        await permissionMatrix.grantPermission(owner.address, PERMISSION_FRAG_ANY);
    });

    // ============================================
    // INITIALIZATION TESTS
    // ============================================

    describe("Initialization", function () {
        it("Should initialize with correct owner", async function () {
            expect(await agentArchetype.owner()).to.equal(owner.address);
        });

        it("Should set PermissionMatrix address", async function () {
            expect(await agentArchetype.permissionMatrix()).to.equal(
                await permissionMatrix.getAddress()
            );
        });

        it("Should set AuditLog address", async function () {
            expect(await agentArchetype.auditLog()).to.equal(
                await auditLog.getAddress()
            );
        });

        it("Should initialize subsidy configuration", async function () {
            expect(await agentArchetype.subsidyThreshold()).to.equal(
                ethers.parseEther("0.005")
            );
            expect(await agentArchetype.subsidyAmount()).to.equal(
                ethers.parseEther("0.001")
            );
        });
    });

    // ============================================
    // MINT AGENT TESTS
    // ============================================

    describe("Mint Agent", function () {
        it("Should mint agent with valid permission", async function () {
            const agentId = ethers.id("test-agent-1");
            const nltfTaskId = ethers.id("nltf-task-1");

            await expect(
                agentArchetype.connect(user1).mintAgent(
                    agentId,
                    nltfTaskId,
                    testProfileCID
                )
            ).to.emit(agentArchetype, "AgentMinted")
             .withArgs(
                 agentId,
                 nltfTaskId,
                 testProfileCID,
                 user1.address,
                 await getBlockTimestamp()
             );

            // Verify agent state
            expect(await agentArchetype.isAgentActive(agentId)).to.be.true;
            expect(await agentArchetype.agentProfiles(agentId)).to.equal(testProfileCID);
            expect(await agentArchetype.agentSigner(agentId)).to.equal(user1.address);
            expect(await agentArchetype.linkedNLTFTask(agentId)).to.equal(nltfTaskId);
        });

        it("Should reject mint without permission", async function () {
            const agentId = ethers.id("test-agent-2");
            const nltfTaskId = ethers.id("nltf-task-2");

            await expect(
                agentArchetype.connect(user2).mintAgent(
                    agentId,
                    nltfTaskId,
                    testProfileCID
                )
            ).to.be.revertedWith("AgentArchetype: Permission denied");
        });

        it("Should reject duplicate agent ID", async function () {
            const agentId = ethers.id("duplicate-agent");
            const nltfTaskId = ethers.id("nltf-task-dup");

            // First mint succeeds
            await agentArchetype.connect(user1).mintAgent(
                agentId,
                nltfTaskId,
                testProfileCID
            );

            // Second mint fails
            await expect(
                agentArchetype.connect(user1).mintAgent(
                    agentId,
                    nltfTaskId,
                    testProfileCID
                )
            ).to.be.revertedWith("AgentArchetype: Agent exists");
        });

        it("Should reject empty profile CID", async function () {
            const agentId = ethers.id("empty-profile-agent");
            const nltfTaskId = ethers.id("nltf-task-empty");

            await expect(
                agentArchetype.connect(user1).mintAgent(
                    agentId,
                    nltfTaskId,
                    ""
                )
            ).to.be.revertedWith("AgentArchetype: Empty profile CID");
        });

        it("Should track user agents", async function () {
            const agentId1 = ethers.id("user-agent-1");
            const agentId2 = ethers.id("user-agent-2");
            const nltfTaskId = ethers.id("nltf-task-track");

            await agentArchetype.connect(user1).mintAgent(agentId1, nltfTaskId, testProfileCID);
            await agentArchetype.connect(user1).mintAgent(agentId2, nltfTaskId, testProfileCID);

            const userAgents = await agentArchetype.getUserAgents(user1.address);
            expect(userAgents.length).to.equal(2);
            expect(userAgents[0]).to.equal(agentId1);
            expect(userAgents[1]).to.equal(agentId2);

            const stats = await agentArchetype.getUserStats(user1.address);
            expect(stats.minted).to.equal(2);
            expect(stats.activeCount).to.equal(2);
        });
    });

    // ============================================
    // FRAG AGENT TESTS
    // ============================================

    describe("Frag Agent", function () {
        let agentId: string;
        let nltfTaskId: string;

        beforeEach(async function () {
            agentId = ethers.id("frag-test-agent");
            nltfTaskId = ethers.id("frag-nltf-task");
            
            await agentArchetype.connect(user1).mintAgent(
                agentId,
                nltfTaskId,
                testProfileCID
            );
        });

        it("Should frag agent by signer", async function () {
            await expect(
                agentArchetype.connect(user1).fragAgent(
                    agentId,
                    testOutcomeCID,
                    true
                )
            ).to.emit(agentArchetype, "AgentFragged")
             .withArgs(
                 agentId,
                 nltfTaskId,
                 testOutcomeCID,
                 true,
                 await getBlockTimestamp()
             );

            // Verify fragged state
            expect(await agentArchetype.isAgentActive(agentId)).to.be.false;
            expect(await agentArchetype.agentOutcome(agentId)).to.equal(testOutcomeCID);
            
            // Archetype profile preserved for regen
            expect(await agentArchetype.agentProfiles(agentId)).to.equal(testProfileCID);
        });

        it("Should frag agent by admin with FRAG_ANY permission", async function () {
            await expect(
                agentArchetype.connect(owner).fragAgent(
                    agentId,
                    testOutcomeCID,
                    false
                )
            ).to.emit(agentArchetype, "AgentFragged");

            expect(await agentArchetype.isAgentActive(agentId)).to.be.false;
        });

        it("Should reject frag by unauthorized user", async function () {
            await expect(
                agentArchetype.connect(user2).fragAgent(
                    agentId,
                    testOutcomeCID,
                    true
                )
            ).to.be.revertedWith("AgentArchetype: Not authorized to frag");
        });

        it("Should reject double frag", async function () {
            await agentArchetype.connect(user1).fragAgent(
                agentId,
                testOutcomeCID,
                true
            );

            await expect(
                agentArchetype.connect(user1).fragAgent(
                    agentId,
                    testOutcomeCID,
                    true
                )
            ).to.be.revertedWith("AgentArchetype: Already fragged");
        });

        it("Should track frag statistics", async function () {
            await agentArchetype.connect(user1).fragAgent(
                agentId,
                testOutcomeCID,
                true
            );

            const stats = await agentArchetype.getUserStats(user1.address);
            expect(stats.fragged).to.equal(1);
            expect(stats.activeCount).to.equal(0);
        });
    });

    // ============================================
    // REGEN AGENT TESTS
    // ============================================

    describe("Regen Agent", function () {
        let oldAgentId: string;
        let nltfTaskId: string;

        beforeEach(async function () {
            oldAgentId = ethers.id("regen-old-agent");
            nltfTaskId = ethers.id("regen-nltf-task");
            
            await agentArchetype.connect(user1).mintAgent(
                oldAgentId,
                nltfTaskId,
                testProfileCID
            );
            
            // Frag the old agent
            await agentArchetype.connect(user1).fragAgent(
                oldAgentId,
                testOutcomeCID,
                true
            );
        });

        it("Should regenerate agent from archetype", async function () {
            const newAgentId = ethers.id("regen-new-agent");
            const newNltfTaskId = ethers.id("regen-new-nltf-task");

            await expect(
                agentArchetype.connect(user1).regenAgent(
                    oldAgentId,
                    newAgentId,
                    newNltfTaskId
                )
            ).to.emit(agentArchetype, "AgentRegenerated")
             .withArgs(
                 oldAgentId,
                 newAgentId,
                 user1.address,
                 await getBlockTimestamp()
             );

            // New agent active with same profile
            expect(await agentArchetype.isAgentActive(newAgentId)).to.be.true;
            expect(await agentArchetype.agentProfiles(newAgentId)).to.equal(testProfileCID);
        });

        it("Should reject regen by non-original signer", async function () {
            const newAgentId = ethers.id("regen-unauthorized");
            const newNltfTaskId = ethers.id("regen-unauth-task");

            // Grant spawn permission to user2
            await permissionMatrix.grantPermission(user2.address, PERMISSION_SPAWN_AGENTS);

            await expect(
                agentArchetype.connect(user2).regenAgent(
                    oldAgentId,
                    newAgentId,
                    newNltfTaskId
                )
            ).to.be.revertedWith("AgentArchetype: Can only regen your own agents");
        });

        it("Should reject regen with existing new agent ID", async function () {
            const newAgentId = ethers.id("regen-existing");
            const newNltfTaskId = ethers.id("regen-existing-task");

            // Mint the new agent ID first
            await agentArchetype.connect(user1).mintAgent(
                newAgentId,
                newNltfTaskId,
                testProfileCID
            );

            await expect(
                agentArchetype.connect(user1).regenAgent(
                    oldAgentId,
                    newAgentId,
                    newNltfTaskId
                )
            ).to.be.revertedWith("AgentArchetype: New agent exists");
        });
    });

    // ============================================
    // POST-QUANTUM TESTS
    // ============================================

    describe("Post-Quantum Signatures", function () {
        let agentId: string;

        beforeEach(async function () {
            agentId = ethers.id("pq-test-agent");
            const nltfTaskId = ethers.id("pq-nltf-task");
            
            await agentArchetype.connect(user1).mintAgent(
                agentId,
                nltfTaskId,
                testProfileCID
            );
        });

        it("Should store post-quantum signature hash", async function () {
            const sigHash = ethers.id("falcon-signature-hash");

            await expect(
                agentArchetype.connect(user1).setPostQuantumSigHash(agentId, sigHash)
            ).to.emit(agentArchetype, "PostQuantumSigStored")
             .withArgs(agentId, sigHash, await getBlockTimestamp());

            expect(await agentArchetype.postQuantumSigHash(agentId)).to.equal(sigHash);
        });

        it("Should verify post-quantum signature hash", async function () {
            const sigHash = ethers.id("verify-pq-sig");
            await agentArchetype.connect(user1).setPostQuantumSigHash(agentId, sigHash);

            expect(
                await agentArchetype.verifyPostQuantumSig(agentId, sigHash)
            ).to.be.true;

            expect(
                await agentArchetype.verifyPostQuantumSig(agentId, ethers.id("wrong-hash"))
            ).to.be.false;
        });

        it("Should reject PQ sig from non-signer", async function () {
            const sigHash = ethers.id("unauthorized-pq-sig");

            await expect(
                agentArchetype.connect(user2).setPostQuantumSigHash(agentId, sigHash)
            ).to.be.revertedWith("AgentArchetype: Not your agent");
        });
    });

    // ============================================
    // GAS SUBSIDY TESTS
    // ============================================

    describe("Gas Subsidy", function () {
        beforeEach(async function () {
            // Grant spawn permission to lowBalanceUser
            await permissionMatrix.grantPermission(lowBalanceUser.address, PERMISSION_SPAWN_AGENTS);

            // Fund subsidy pool
            await agentArchetype.fundSubsidyPool({ value: ethers.parseEther("1.0") });
        });

        it("Should fund subsidy pool", async function () {
            const initialPool = await agentArchetype.subsidyPool();
            const fundAmount = ethers.parseEther("0.5");

            await expect(
                agentArchetype.connect(user1).fundSubsidyPool({ value: fundAmount })
            ).to.emit(agentArchetype, "SubsidyPoolFunded")
             .withArgs(user1.address, fundAmount, initialPool + fundAmount);
        });

        it("Should receive ETH and add to subsidy pool", async function () {
            const initialPool = await agentArchetype.subsidyPool();
            const sendAmount = ethers.parseEther("0.1");

            await owner.sendTransaction({
                to: await agentArchetype.getAddress(),
                value: sendAmount
            });

            expect(await agentArchetype.subsidyPool()).to.equal(initialPool + sendAmount);
        });

        it("Should update subsidy configuration", async function () {
            const newThreshold = ethers.parseEther("0.01");
            const newAmount = ethers.parseEther("0.002");

            await agentArchetype.updateSubsidyConfig(newThreshold, newAmount);

            expect(await agentArchetype.subsidyThreshold()).to.equal(newThreshold);
            expect(await agentArchetype.subsidyAmount()).to.equal(newAmount);
        });

        it("Should withdraw subsidy funds (owner only)", async function () {
            const withdrawAmount = ethers.parseEther("0.5");
            const initialPool = await agentArchetype.subsidyPool();

            await agentArchetype.withdrawSubsidy(withdrawAmount);

            expect(await agentArchetype.subsidyPool()).to.equal(
                initialPool - withdrawAmount
            );
        });
    });

    // ============================================
    // VIEW FUNCTIONS TESTS
    // ============================================

    describe("View Functions", function () {
        let agentId: string;
        let nltfTaskId: string;

        beforeEach(async function () {
            agentId = ethers.id("view-test-agent");
            nltfTaskId = ethers.id("view-nltf-task");
            
            await agentArchetype.connect(user1).mintAgent(
                agentId,
                nltfTaskId,
                testProfileCID
            );
        });

        it("Should return correct agent details", async function () {
            const details = await agentArchetype.getAgentDetails(agentId);

            expect(details.profile).to.equal(testProfileCID);
            expect(details.signer).to.equal(user1.address);
            expect(details.nltfTask).to.equal(nltfTaskId);
            expect(details.active).to.be.true;
            expect(details.fraggedAt).to.equal(0);
        });

        it("Should return updated details after frag", async function () {
            await agentArchetype.connect(user1).fragAgent(
                agentId,
                testOutcomeCID,
                true
            );

            const details = await agentArchetype.getAgentDetails(agentId);

            expect(details.active).to.be.false;
            expect(details.fraggedAt).to.be.gt(0);
        });
    });

    // ============================================
    // ADMIN FUNCTIONS TESTS
    // ============================================

    describe("Admin Functions", function () {
        it("Should pause and unpause contract", async function () {
            await agentArchetype.pause();
            expect(await agentArchetype.paused()).to.be.true;

            const agentId = ethers.id("paused-agent");
            await expect(
                agentArchetype.connect(user1).mintAgent(
                    agentId,
                    ethers.id("task"),
                    testProfileCID
                )
            ).to.be.revertedWith("Pausable: paused");

            await agentArchetype.unpause();
            expect(await agentArchetype.paused()).to.be.false;
        });

        it("Should update PermissionMatrix address", async function () {
            const newAddress = user2.address; // Just for testing
            
            await agentArchetype.setPermissionMatrix(newAddress);
            expect(await agentArchetype.permissionMatrix()).to.equal(newAddress);
        });

        it("Should transfer ownership", async function () {
            await agentArchetype.transferOwnership(user1.address);
            expect(await agentArchetype.owner()).to.equal(user1.address);
        });

        it("Should reject admin calls from non-owner", async function () {
            await expect(
                agentArchetype.connect(user1).pause()
            ).to.be.revertedWith("AgentArchetype: Not owner");

            await expect(
                agentArchetype.connect(user1).transferOwnership(user2.address)
            ).to.be.revertedWith("AgentArchetype: Not owner");
        });
    });

    // ============================================
    // INTEGRATION TESTS
    // ============================================

    describe("Full Lifecycle Integration", function () {
        it("Should complete full agent lifecycle: mint → execute → frag", async function () {
            const agentId = ethers.id("lifecycle-agent");
            const nltfTaskId = ethers.id("lifecycle-task");

            // 1. Mint agent
            await agentArchetype.connect(user1).mintAgent(
                agentId,
                nltfTaskId,
                testProfileCID
            );
            expect(await agentArchetype.isAgentActive(agentId)).to.be.true;

            // 2. Simulate task execution (would be off-chain)
            // Agent operates, processes data, produces outcome

            // 3. Frag agent with success
            await agentArchetype.connect(user1).fragAgent(
                agentId,
                testOutcomeCID,
                true
            );
            expect(await agentArchetype.isAgentActive(agentId)).to.be.false;

            // 4. Verify stats
            const stats = await agentArchetype.getUserStats(user1.address);
            expect(stats.minted).to.equal(1);
            expect(stats.fragged).to.equal(1);
            expect(stats.activeCount).to.equal(0);
        });

        it("Should support multiple concurrent agents", async function () {
            const agents = [
                ethers.id("concurrent-1"),
                ethers.id("concurrent-2"),
                ethers.id("concurrent-3")
            ];
            const nltfTaskId = ethers.id("concurrent-task");

            // Mint all agents
            for (const agentId of agents) {
                await agentArchetype.connect(user1).mintAgent(
                    agentId,
                    nltfTaskId,
                    testProfileCID
                );
            }

            let stats = await agentArchetype.getUserStats(user1.address);
            expect(stats.activeCount).to.equal(3);

            // Frag first two
            await agentArchetype.connect(user1).fragAgent(agents[0], testOutcomeCID, true);
            await agentArchetype.connect(user1).fragAgent(agents[1], testOutcomeCID, false);

            stats = await agentArchetype.getUserStats(user1.address);
            expect(stats.activeCount).to.equal(1);
            expect(stats.fragged).to.equal(2);
        });
    });

    // ============================================
    // HELPER FUNCTIONS
    // ============================================

    async function getBlockTimestamp(): Promise<number> {
        const block = await ethers.provider.getBlock("latest");
        return block!.timestamp;
    }
});
