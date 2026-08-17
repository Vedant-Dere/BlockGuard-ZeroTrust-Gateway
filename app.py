import csv
import json
import os
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from web3 import Web3
import boto3

app = Flask(__name__)
CORS(app)

# --- CONFIGURATION ---
GANACHE_URL = "http://127.0.0.1:7545"
CONTRACT_ADDRESS = "0x09F27E5113F95Fd20871074C8C71e93aaE1f48d8" 

# --- AWS SETUP ---
AWS_READY = True 
S3_BUCKET = os.getenv("AWS_BUCKET_NAME", "blockguard-vault") 
AWS_ACCESS_KEY = os.getenv("AWS_ACCESS_KEY_ID", "YOUR_ACCESS_KEY_HERE")
AWS_SECRET_KEY = os.getenv("AWS_SECRET_ACCESS_KEY", "YOUR_SECRET_KEY_HERE")
AWS_REGION = os.getenv("AWS_REGION", "ap-south-1")

FILE_POLICIES = {
    "Employee_Salaries_INR.csv": {"dept": "Finance", "clearance": 2},
    "Q4_Financial_Report_INR.pdf": {"dept": "Finance", "clearance": 1},
    "AWS_Root_Access_Keys.csv": {"dept": "IT", "clearance": 2},
    "Server_Architecture_Diagram.txt": {"dept": "IT", "clearance": 1},
    "Upcoming_Terminations_List.csv": {"dept": "HR", "clearance": 2},
    "New_Hire_Onboarding_Guide.txt": {"dept": "HR", "clearance": 1}
}

# --- INITIALIZATION ---
w3 = Web3(Web3.HTTPProvider(GANACHE_URL))
admin_account = w3.eth.accounts[0]

CONTRACT_ABI = [
    {"inputs": [], "stateMutability": "nonpayable", "type": "constructor"},
    {"inputs": [{"internalType": "string", "name": "_empId", "type": "string"}, {"internalType": "string", "name": "_requiredDept", "type": "string"}, {"internalType": "uint8", "name": "_minClearance", "type": "uint8"}], "name": "evaluateAccess", "outputs": [{"internalType": "bool", "name": "", "type": "bool"}], "stateMutability": "view", "type": "function"},
    {"inputs": [{"internalType": "string", "name": "_empId", "type": "string"}], "name": "getAttributes", "outputs": [{"internalType": "string", "name": "", "type": "string"}, {"internalType": "uint8", "name": "", "type": "uint8"}, {"internalType": "bool", "name": "", "type": "bool"}], "stateMutability": "view", "type": "function"},
    {"inputs": [{"internalType": "string", "name": "_empId", "type": "string"}, {"internalType": "string", "name": "_dept", "type": "string"}, {"internalType": "uint8", "name": "_clearance", "type": "uint8"}], "name": "setAttributes", "outputs": [], "stateMutability": "nonpayable", "type": "function"},
    {"inputs": [{"internalType": "string", "name": "_empId", "type": "string"}, {"internalType": "string", "name": "_action", "type": "string"}, {"internalType": "string", "name": "_status", "type": "string"}], "name": "logAction", "outputs": [], "stateMutability": "nonpayable", "type": "function"},
    {"inputs": [], "name": "getAllLogs", "outputs": [{"components": [{"internalType": "string", "name": "empId", "type": "string"}, {"internalType": "string", "name": "action", "type": "string"}, {"internalType": "string", "name": "status", "type": "string"}, {"internalType": "uint256", "name": "timestamp", "type": "uint256"}], "internalType": "struct AccessControl.AuditLog[]", "name": "", "type": "tuple[]"}], "stateMutability": "view", "type": "function"}
]

# Robust Contract Loading
try:
    clean_addr = CONTRACT_ADDRESS.strip()
    contract = w3.eth.contract(address=clean_addr, abi=CONTRACT_ABI)
    print(f"Backend connected to Blockchain: {clean_addr}")
except Exception as e:
    print(f"Initialization Error: {e}")
    contract = None

if AWS_READY:
    s3_client = boto3.client('s3', aws_access_key_id=AWS_ACCESS_KEY, aws_secret_access_key=AWS_SECRET_KEY, region_name=AWS_REGION)

# --- ROUTES ---

@app.route('/')
def serve_ui():
    return send_from_directory('.', 'index.html')

@app.route('/login', methods=['POST'])
def login():
    data = request.json
    emp_id, password = data.get('empId'), data.get('password')
    valid_user = None
    with open('employees.csv', mode='r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            if row['emp_id'] == emp_id and row['password'] == password:
                valid_user = row; break
    if not valid_user: return jsonify({"status": "failed"}), 401
    
    try:
        attrs = contract.functions.getAttributes(emp_id).call()
        return jsonify({"status": "success", "user": {"name": valid_user['name']}, "department": attrs[0], "clearance": attrs[1]})
    except:
        return jsonify({"status": "success", "user": {"name": valid_user['name']}, "department": "None", "clearance": 0})

@app.route('/sync-identity', methods=['POST'])
def sync_identity():
    data = request.json
    emp_id = data.get('empId')
    try:
        attrs = contract.functions.getAttributes(emp_id).call()
        return jsonify({"status": "success", "department": attrs[0], "clearance": attrs[1]})
    except Exception as e:
        print(f"Sync Error for {emp_id}: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/grant-access', methods=['POST'])
def grant_access():
    data = request.json
    req, target, dept, clr = data['requesterId'], data['targetId'], data['department'], int(data['clearance'])
    if target == "EMP-000" and req != "EMP-000":
        return jsonify({"status": "error", "message": "Root Protection Active"}), 403
    try:
        contract.functions.setAttributes(target, dept, clr).transact({'from': admin_account})
        contract.functions.logAction(target, f"UPDATE: {dept} L{clr}", "LEDGER UPDATED").transact({'from': admin_account})
        return jsonify({"status": "success"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/request-file', methods=['POST'])
def request_file():
    data = request.json
    emp_id, filename = data['empId'], data['fileName']
    policy = FILE_POLICIES.get(filename, {"dept": "All", "clearance": 5})
    try:
        if emp_id == "EMP-000":
            url = s3_client.generate_presigned_url('get_object', Params={'Bucket': S3_BUCKET, 'Key': filename}, ExpiresIn=300) if AWS_READY else "#"
            contract.functions.logAction(emp_id, f"DOWNLOAD {filename}", "GRANTED (BREAK-GLASS)").transact({'from': admin_account})
            return jsonify({"status": "success", "url": url})

        if contract.functions.evaluateAccess(emp_id, policy['dept'], policy['clearance']).call():
            url = s3_client.generate_presigned_url('get_object', Params={'Bucket': S3_BUCKET, 'Key': filename}, ExpiresIn=300) if AWS_READY else "#"
            contract.functions.logAction(emp_id, f"DOWNLOAD {filename}", "SUCCESS").transact({'from': admin_account})
            return jsonify({"status": "success", "url": url})
        else:
            contract.functions.logAction(emp_id, f"ATTEMPT {filename}", "DENIED (ABAC)").transact({'from': admin_account})
            return jsonify({"status": "denied", "message": "Policy Violation"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/hostile-takeover', methods=['POST'])
def hostile_takeover():
    data = request.json
    culprit = data.get('requesterId', 'INSIDER')
    try:
        contract.functions.setAttributes("EMP-000", "REVOKED", 0).transact({'from': admin_account})
        contract.functions.logAction(culprit, "REVOKE ROOT ACCESS", "MALICIOUS ATTACK").transact({'from': admin_account})
        return jsonify({"status": "success"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/audit-logs', methods=['GET'])
def get_audit_logs():
    try:
        logs = contract.functions.getAllLogs().call()
        formatted = [{"empId": l[0], "action": l[1], "status": l[2], "timestamp": l[3]} for l in logs]
        return jsonify({"status": "success", "logs": formatted[::-1]})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    app.run(port=5000, debug=True)