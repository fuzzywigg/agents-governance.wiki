require("@nomicfoundation/hardhat-toolbox");
require("@openzeppelin/hardhat-upgrades");
require("dotenv").config({ path: "../.env" });

/**
 * Hardhat Configuration
 * FUZZYWIGG-AI Web3 Agent Swarm
 * 
 * Networks:
 * - hardhat: Local development
 * - base-sepolia: Base testnet (primary)
 * - base-mainnet: Base production
 * - sepolia: Ethereum testnet
 */

const PRIVATE_KEY = process.env.WALLET_PRIVATE_KEY || process.env.PRIVATE_KEY || "";
const ETHERSCAN_API_KEY = process.env.ETHERSCAN_API_KEY || "";
const BASESCAN_API_KEY = process.env.BASESCAN_API_KEY || "";

// Validate configuration
if (!PRIVATE_KEY && process.env.NODE_ENV !== "test") {
    console.warn("⚠️  Warning: No private key configured. Deployment will fail.");
}

module.exports = {
    solidity: {
        version: "0.8.20",
        settings: {
            optimizer: {
                enabled: true,
                runs: 200
            },
            viaIR: true
        }
    },
    
    networks: {
        // Local development
        hardhat: {
            chainId: 31337,
            allowUnlimitedContractSize: true
        },
        
        // Base Sepolia Testnet (Primary)
        "base-sepolia": {
            url: process.env.BASE_SEPOLIA_RPC || "https://sepolia.base.org",
            chainId: 84532,
            accounts: PRIVATE_KEY ? [PRIVATE_KEY] : [],
            gasPrice: "auto",
            gas: "auto",
            timeout: 60000
        },
        
        // Base Mainnet
        "base-mainnet": {
            url: process.env.BASE_MAINNET_RPC || "https://mainnet.base.org",
            chainId: 8453,
            accounts: PRIVATE_KEY ? [PRIVATE_KEY] : [],
            gasPrice: "auto",
            gas: "auto",
            timeout: 120000
        },
        
        // Ethereum Sepolia Testnet
        sepolia: {
            url: process.env.ETHEREUM_SEPOLIA_RPC || `https://sepolia.infura.io/v3/${process.env.INFURA_API_KEY}`,
            chainId: 11155111,
            accounts: PRIVATE_KEY ? [PRIVATE_KEY] : [],
            gasPrice: "auto",
            timeout: 60000
        },
        
        // Ethereum Mainnet
        mainnet: {
            url: process.env.ETHEREUM_MAINNET_RPC || `https://mainnet.infura.io/v3/${process.env.INFURA_API_KEY}`,
            chainId: 1,
            accounts: PRIVATE_KEY ? [PRIVATE_KEY] : [],
            gasPrice: "auto",
            timeout: 120000
        }
    },
    
    etherscan: {
        apiKey: {
            mainnet: ETHERSCAN_API_KEY,
            sepolia: ETHERSCAN_API_KEY,
            base: BASESCAN_API_KEY,
            baseSepolia: BASESCAN_API_KEY,
            "base-sepolia": BASESCAN_API_KEY
        },
        customChains: [
            {
                network: "base-sepolia",
                chainId: 84532,
                urls: {
                    apiURL: "https://api-sepolia.basescan.org/api",
                    browserURL: "https://sepolia.basescan.org"
                }
            },
            {
                network: "base",
                chainId: 8453,
                urls: {
                    apiURL: "https://api.basescan.org/api",
                    browserURL: "https://basescan.org"
                }
            }
        ]
    },
    
    paths: {
        sources: "./contracts",
        tests: "./test",
        cache: "./cache",
        artifacts: "./artifacts"
    },
    
    mocha: {
        timeout: 120000
    },
    
    gasReporter: {
        enabled: process.env.REPORT_GAS === "true",
        currency: "USD",
        gasPrice: 21,
        coinmarketcap: process.env.COINMARKETCAP_API_KEY
    }
};
