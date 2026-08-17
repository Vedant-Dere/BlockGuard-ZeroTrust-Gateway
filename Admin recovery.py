import json
from web3 import Web3

# --- CONFIGURATION ---
GANACHE_URL = "http://127.0.0.1:7545"

CONTRACT_ADDRESS = "0x09F27E5113F95Fd20871074C8C71e93aaE1f48d8" 

w3 = Web3(Web3.HTTPProvider(GANACHE_URL))
admin_account = w3.eth.accounts[0] # Your Ganache wallet

CONTRACT_ABI = [
    {"inputs": [{"internalType": "string", "name": "_empId", "type": "string"}, {"internalType": "string", "name": "_dept", "type": "string"}, {"internalType": "uint8", "name": "_clearance", "type": "uint8"}], "name": "setAttributes", "outputs": [], "stateMutability": "nonpayable", "type": "function"},
    {"inputs": [{"internalType": "string", "name": "_empId", "type": "string"}, {"internalType": "string", "name": "_action", "type": "string"}, {"internalType": "string", "name": "_status", "type": "string"}], "name": "logAction", "outputs": [], "stateMutability": "nonpayable", "type": "function"}
]

def restore_system_state():
    print(f"--- BlockGuard: Root Account Restoration ---")
    
    if CONTRACT_ADDRESS.startswith("PASTE_"):
        print("ERROR: Please update line 10 with the address from deploy.py")
        return

    try:
        contract = w3.eth.contract(address=CONTRACT_ADDRESS, abi=CONTRACT_ABI)
        
        # Restore SYSTEM ROOT (EMP-000) to Level 3
        print("Restoring EMP-000 (System Root) to System Root (L3)...")
        w3.eth.wait_for_transaction_receipt(
            contract.functions.setAttributes("EMP-000", "IT Infrastructure", 3).transact({'from': admin_account})
        )

        # Log the recovery to the blockchain audit trail
        contract.functions.logAction("SYSTEM-MASTER", "ROOT RECOVERY", "EMP-000 RESTORED").transact({'from': admin_account})
        
        print(f"SUCCESS: EMP-000 restored on contract {CONTRACT_ADDRESS}")
        print("Now restart app.py and refresh your browser.")

    except Exception as e:
        print(f"ERROR: {e}")

if __name__ == "__main__":
    restore_system_state()