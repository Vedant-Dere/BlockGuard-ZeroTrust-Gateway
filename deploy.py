import json
import os
from web3 import Web3
from solcx import compile_standard, install_solc

# 1. Configuration
GANACHE_URL = "http://127.0.0.1:7545"
SOLC_VERSION = '0.8.14' 

print(f"--- Enterprise Blockchain Deployment ---")

# 2. Install Compiler
print(f"[1/5] Checking Solidity Compiler ({SOLC_VERSION})...")
try:
    install_solc(SOLC_VERSION)
except Exception as e:
    print(f"      (Compiler might already be installed: {e})")

# 3. Connect to Network
print("[2/5] Connecting to Ganache...")
w3 = Web3(Web3.HTTPProvider(GANACHE_URL))
if not w3.is_connected():
    print("❌ ERROR: Ganache is offline. Please start the workspace.")
    exit()
admin_account = w3.eth.accounts[0]
print(f"      Connected. Deployer: {admin_account}")

# 4. Compile Contract
print("[3/5] Compiling Source Code...")
with open("AccessControl.sol", "r") as file:
    source_code = file.read()

compiled_sol = compile_standard(
    {
        "language": "Solidity",
        "sources": {"AccessControl.sol": {"content": source_code}},
        "settings": {"outputSelection": {"*": {"*": ["abi", "metadata", "evm.bytecode"]}}},
    },
    solc_version=SOLC_VERSION,
)

bytecode = compiled_sol["contracts"]["AccessControl.sol"]["AccessControl"]["evm"]["bytecode"]["object"]
abi = compiled_sol["contracts"]["AccessControl.sol"]["AccessControl"]["abi"]

# 5. Deploy
print("[4/5] Deploying to Network...")
Contract = w3.eth.contract(abi=abi, bytecode=bytecode)
tx_hash = Contract.constructor().transact({'from': admin_account})
tx_receipt = w3.eth.wait_for_transaction_receipt(tx_hash)

# 6. Output
print("-" * 50)
print("✅ DEPLOYMENT SUCCESSFUL")
print(f"   Contract Address: {tx_receipt.contractAddress}")
print("-" * 50)
print("👉 ACTION REQUIRED: Copy the address above and paste it into app.py")