# Database Scripts

This directory contains the infrastructure-as-code scripts for our local development and AWS sandbox environment.

## Contents
- **`schema.py`**: Uses `boto3` to provision the required NoSQL DynamoDB tables in AWS. It creates 6 tables with the `CustomerServiceAgent_` prefix (Customers, VerificationSessions, Orders, SupportCases, Escalations, AuditLogs).
- **`seed.py`**: Inserts mock data into the DynamoDB tables so that our MCP servers have real records to query during testing.

## Running
To provision the database and seed it, run:
```bash
python database/schema.py
python database/seed.py
```
