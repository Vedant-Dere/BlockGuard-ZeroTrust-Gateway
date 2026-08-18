# BlockGuard: Enterprise Access Gateway
![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![AWS](https://img.shields.io/badge/AWS-Zero%20Trust-orange.svg)
![Solidity](https://img.shields.io/badge/Solidity-Web3-lightgrey.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## 📌 Project Overview
**BlockGuard** is an Enterprise Access Gateway that implements Web3 Attribute-Based Access Control (ABAC) combined with an AWS Zero-Trust architecture. 

By migrating traditional, centralized authorization logic to an immutable Ethereum smart contract, BlockGuard structurally eliminates insider threats, rogue administrators, and standard database manipulation vulnerabilities.

---

## 🏗️ Architecture & Workflow

```mermaid
sequenceDiagram
    participant User
    participant Flask API
    participant Ethereum Smart Contract
    participant AWS S3 (Zero-Trust)

    User->>Flask API: Request secured file
    Flask API->>Ethereum Smart Contract: Evaluate access policy (ABAC)
    Ethereum Smart Contract-->>Flask API: Cryptographic authorization + Log Action
    Flask API->>AWS S3 (Zero-Trust): Generate presigned URL
    AWS S3 (Zero-Trust)-->>Flask API: Temporary URL (300s TTL)
    Flask API-->>User: Secure download link
```

BlockGuard operates by strictly decoupling identity verification from object delivery:
1. **User Request:** A user requests a secured file via the Flask API.
2. **Blockchain Evaluation:** The Python middleware executes the on-chain `evaluateAccess` policy, mathematically validating the user's `department` and numeric `clearanceLevel` against the document's strict policy rules.
3. **Immutable Logging:** Every authorization attempt—whether granted or denied—triggers a `logAction` function, cementing the transaction permanently onto the distributed ledger.
4. **AWS Zero-Trust Generation:** Only upon receiving a positive cryptographic authorization from the blockchain does the Python backend trigger AWS Boto3. It generates an ephemeral, highly restricted presigned URL for the target S3 object, valid for exactly 300 seconds.

---

## 🛠️ Tech Stack
*   **Cloud Infrastructure:** AWS (IAM, S3 Zero-Trust storage)
*   **Blockchain & Smart Contracts:** Solidity, Web3.py, Ethereum (EVM), Ganache
*   **Middleware:** Python, Flask, Boto3
*   **Frontend:** HTML5, CSS, Vanilla JavaScript (Dynamic Fetch API)

---

## 🎓 Academic / Research Context
This architecture and theoretical deployment methodology were formally presented and accepted at the **INCMAT 2026 conference**. It bridges the structural research gap between decentralized ABAC identity management, immutable audit trails, and ephemeral cloud object delivery. 

For extensive details, refer to the included `BlockGuard_Whitebook.md`.

---

## 🛡️ Enterprise Audit & Compliance
To meet **SOC 2** and enterprise Governance, Risk, and Compliance (GRC) standards, BlockGuard includes advanced AWS configuration blueprints:

*   **[IAM Zero-Trust Policy](./compliance/IAM_ZeroTrust_Policy.json):** A highly restrictive JSON policy enforcing environmental ABAC (IP whitelisting, MFA enforcement, and KMS encryption) to secure the underlying S3 vault.
*   **[CloudTrail SOC 2 Setup SOP](./compliance/CloudTrail_SOC2_Setup.md):** A detailed standard operating procedure for configuring immutable, cryptographically validated audit logging.

---

## 🚀 Setup & Local Deployment

### 1. Prerequisites
*   Python 3.8+
*   Ganache (CLI or Desktop UI)
*   AWS CLI configured with active credentials and an S3 bucket

### 2. Blockchain Initialization
1. Launch your local Ganache workspace (default `http://127.0.0.1:7545`).
2. Run the deployment script to compile and deploy the smart contract:
   ```bash
   python deploy.py
   ```
3. Note the deployed **Contract Address**.

### 3. Backend Configuration
1. Install Python dependencies:
   ```bash
   pip install flask boto3 web3 py-solc-x
   ```
2. Set your environment variables (or rely on local defaults) for AWS connectivity:
   ```bash
   export AWS_ACCESS_KEY_ID="YOUR_ACCESS_KEY"
   export AWS_SECRET_ACCESS_KEY="YOUR_SECRET_KEY"
   export AWS_REGION="ap-south-1"
   export AWS_BUCKET_NAME="blockguard-vault"
   ```
3. Open `app.py` and ensure the `CONTRACT_ADDRESS` matches your deployed address.

### 4. Running the Application
1. Start the Flask middleware:
   ```bash
   python app.py
   ```
2. Open `index.html` in your modern web browser to access the dynamic enterprise dashboard.
