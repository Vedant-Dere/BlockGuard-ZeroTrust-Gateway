# Standard Operating Procedure: AWS CloudTrail Configuration for SOC 2 Compliance

## 1. Objective
To configure AWS CloudTrail to capture comprehensive audit logs of all management and data events across the BlockGuard AWS environment, ensuring compliance with **SOC 2 (Security and Processing Integrity criteria)** and providing forensic evidence for the immutable Ethereum ABAC logs.

## 2. Prerequisites
*   AWS Administrator Access.
*   An existing Amazon S3 bucket dedicated exclusively to audit logs (e.g., `blockguard-audit-logs`).
*   An existing AWS KMS Customer Managed Key (CMK) for log encryption.

## 3. Configuration Steps

### Step 1: Create an Organizational Trail
*Why: SOC 2 requires that logging cannot be bypassed by creating resources in unmonitored regions or accounts.*
1. Navigate to the **AWS CloudTrail Console**.
2. Click **Create trail**.
3. Name the trail: `BlockGuard-SOC2-Compliance-Trail`.
4. Check **Enable for all accounts in my organization** (if using AWS Organizations).
5. Select **Create a new S3 bucket** or choose the existing `blockguard-audit-logs` bucket.
6. **Crucial:** Ensure **Log file SSE-KMS encryption** is **Enabled** and select your KMS key.
7. **Crucial:** Ensure **Log file validation** is **Enabled**. (This mathematically proves to an auditor that logs have not been tampered with).

### Step 2: Configure Event Types
*Why: We must log both infrastructure changes (Management) and file accesses (Data).*
1. Under **Events**, select **Management events**.
   - Check both **Read** and **Write** API activity.
2. Select **Data events**.
   - Data event type: **S3**.
   - Log selector template: **Log all events**.
   - This ensures every time the Flask backend generates a presigned URL and a user downloads a file, the exact IP, time, and identity are logged.

### Step 3: Secure the CloudTrail S3 Bucket
*Why: Auditors will check if attackers could delete the logs to cover their tracks.*
1. Navigate to the **S3 Console** -> `blockguard-audit-logs`.
2. Go to **Properties** -> **Object Lock**.
3. Enable **Object Lock** in **Compliance Mode** with a retention period of **365 days**.
   - *Result: No one, not even the AWS Root user, can delete or modify the logs for one year.*
4. Go to **Permissions** -> **Bucket Policy**.
5. Ensure the policy explicitly denies `s3:DeleteObject` for all users except the designated log lifecycle manager.

### Step 4: Configure CloudWatch Alarms for Anomaly Detection
*Why: SOC 2 requires continuous monitoring and alerting for unauthorized access.*
1. In CloudTrail, click **Configure CloudWatch Logs**.
2. Set up a metric filter for unauthorized API calls:
   ```text
   { ($.errorCode = "*UnauthorizedOperation") || ($.errorCode = "AccessDenied*") }
   ```
3. Create an SNS Topic (`SOC2-Security-Alerts`) and subscribe the Security Team's email.
4. Create a CloudWatch Alarm that triggers the SNS topic if this metric exceeds 5 occurrences in 5 minutes.

## 4. Audit Evidence Generation
During a SOC 2 audit, provide the auditor with:
1. A screenshot of the CloudTrail settings showing **Log file validation** enabled.
2. The S3 Bucket Policy for `blockguard-audit-logs` proving strict access controls.
3. A sample CloudTrail digest file proving cryptographic integrity.
