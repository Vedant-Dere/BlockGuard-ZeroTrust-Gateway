// SPDX-License-Identifier: MIT
pragma solidity ^0.8.14;

contract AccessControl {
    address public owner;

    struct UserAttributes {
        string department;
        uint8 clearanceLevel;
        bool isActive;
    }
    mapping(string => UserAttributes) public users;

    struct AuditLog {
        string empId;
        string action;
        string status;
        uint256 timestamp;
    }
    AuditLog[] public logs;

    event AttributesUpdated(string indexed empId, string department, uint8 clearance, address indexed admin);
    event AccessAttempt(string indexed empId, string action, string status);

    constructor() {
        owner = msg.sender;
    }

    // FEATURE 2: On-Chain Attribute Storage
    function setAttributes(string memory _empId, string memory _dept, uint8 _clearance) public {
        users[_empId] = UserAttributes(_dept, _clearance, true);
        emit AttributesUpdated(_empId, _dept, _clearance, msg.sender);
    }

    // NEW: Function to read attributes (REQUIRED for Sync to work)
    function getAttributes(string memory _empId) public view returns (string memory, uint8, bool) {
        UserAttributes memory user = users[_empId];
        return (user.department, user.clearanceLevel, user.isActive);
    }

    // ABAC Policy Engine
    function evaluateAccess(string memory _empId, string memory _requiredDept, uint8 _minClearance) public view returns (bool) {
        UserAttributes memory user = users[_empId];
        if (!user.isActive) return false;
        
        if (keccak256(bytes(_requiredDept)) != keccak256(bytes("All")) && 
            keccak256(bytes(user.department)) != keccak256(bytes(_requiredDept))) {
            return false;
        }
        return (user.clearanceLevel >= _minClearance);
    }

    function logAction(string memory _empId, string memory _action, string memory _status) public {
        logs.push(AuditLog(_empId, _action, _status, block.timestamp));
        emit AccessAttempt(_empId, _action, _status);
    }

    // FEATURE 5: Support for Immutable Audit Export
    function getAllLogs() public view returns (AuditLog[] memory) {
        return logs;
    }
}