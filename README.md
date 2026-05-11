# E-Commerce Customer Service Agent

This project is an end-to-end e-commerce customer service system powered by AI agents and human-in-the-loop support. V1 focuses on support-only issue resolution (e.g., Order Tracking after Email + OTP verification), avoiding sales or upsell behavior during critical support moments.

As requested, instead of WhatsApp, we will use a **custom-built customer frontend** as the primary entry point.

## 🏗️ Project Architecture & Directory Structure

The repository is structured to separate frontends, local backend development, and AWS Lambda deployments. We categorize backend logic into **Control Layer**, **AI Agents**, and **MCP Servers**.

```text
Customer_Service_Agents/
├── frontend/                          # User Interfaces
│   ├── customer_frontend/             # Custom customer portal (Primary entry point)
│   ├── human_cs_dashboard/            # Dashboard for human support to handle escalated cases
│   └── admin_dashboard/               # Internal control panel (audit logs, monitoring)
│
├── backend/                           # Local Development & Testing Environment
│   ├── control_layer/                 # Backend Control Layer (API Ingress, Orchestration, State)
│   │   ├── webhook_ingress/           # Receives messages from frontend
│   │   ├── session_manager/           # Tracks active sessions & conversation state
│   │   ├── verification_state/        # Manages Email+OTP verification status
│   │   ├── central_orchestration/     # The ONLY layer allowed to call MCP servers
│   │   └── escalation_manager/        # Handles AI-to-human handoff workflows
│   │
│   ├── agents/                        # AI Agent Layer (Specialized LangChain/LangGraph Agents)
│   │   ├── supervisor_router/         # Routes requests to the correct specialist (Intent-only in V1)
│   │   ├── intent_classifier/         # Identifies request type (tracking, refund, etc.)
│   │   ├── verification_agent/        # Runs verification flow before sensitive data access
│   │   ├── order_tracking_agent/      # V1 main specialist for tracking orders
│   │   ├── refund_return_agent/       # Handles refunds/returns via policy logic
│   │   └── escalation_agent/          # Decides when to trigger human handoff
│   │
│   └── mcp_servers/                   # Model Context Protocol (MCP) Capability Layer
│       ├── order_mcp/                 # Order lookups, shipment status
│       ├── verification_mcp/          # OTP generation & validation
│       ├── case_management_mcp/       # Support case updates & handoff state
│       └── notification_mcp/          # Sends OTP & support notifications
│
├── lambda_deployment/                 # AWS Lambda Production Deployments
│   ├── control_layer/                 # Deployed API Gateway/Lambda functions
│   ├── agents/                        # Packaged AI Agents for serverless execution
│   └── mcp_servers/                   # Serverless MCP capability providers
│
├── docs/                              # Reference documents and business policies for agents to consult
│
└── database/                          # (Optional) DynamoDB table creation scripts/schemas
```

## 🧠 Core System Components

### 1. Frontends
- **Customer Frontend**: The main entry point where customers ask questions, receive OTP prompts, and get automated support.
- **Human CS Dashboard**: Used for V1 escalated cases. AI stops acting once a case is handed over.
- **Admin Dashboard**: Internal control panel for reviewing audit logs and monitoring cases.

### 2. Backend Control Layer
- **Webhook / API Ingress**: Receives incoming requests and routes them to the backend flow.
- **Central Orchestration Service**: The central nervous system. It is the **only** layer permitted to make direct calls to MCP servers for backend actions.

### 3. AI Agent Layer
Powered by specialized agents using Amazon Bedrock and LangChain/LangGraph.
- The **Supervisor / Router Agent** uses the **Intent Classifier** to route tasks.
- **Specialist Agents** (Order Tracking, Refund) handle specific business logic.

### 4. MCP Capability Layer
Standardized interfaces (Model Context Protocol) for agents to interact with backend systems:
- **Order MCP**, **Verification MCP**, **Case Management MCP**, and **Notification MCP**.

## 🗄️ Database Schema (DynamoDB)

The data layer uses separate DynamoDB tables:

1. **Customers**: `customer_id` (PK), `email`, `phone`, `full_name`, timestamps.
2. **VerificationSessions**: `verification_session_id` (PK), `customer_id`, `email`, `otp_code_hash`, `otp_status`, `attempt_count`, timestamps.
3. **Orders**: `order_id` (PK), `customer_id`, `order_number`, `order_status`, `tracking_number`, `shipping_address_summary`.
4. **SupportCases**: `case_id` (PK), `customer_id`, `channel`, `current_intent`, `assigned_agent`, `case_status`, `escalated_flag`.
5. **Escalations**: `escalation_id` (PK), `case_id`, `reason`, `human_agent_id`, `status`.
6. **AuditLogs**: `log_id` (PK), `actor_type`, `actor_id`, `action`, `metadata_json`.

## 🚀 Build Order & Execution Branches

We will build the project iteratively across the following branches:

- **Branch A: Customer Message Entry**
  `Customer Frontend -> API Ingress -> Session Manager -> Router`
- **Branch B: Verification Flow**
  `Router -> Verification Agent -> Central Orchestration -> Verification MCP -> VerificationSessions Table`
- **Branch C: Order Tracking (V1 Primary Use Case)**
  `Router -> Order Tracking Agent -> Central Orchestration -> Order MCP -> Orders Table`
- **Branch D: Escalation to Human CS**
  `Specialist Agent -> Escalation Agent -> Escalation Manager -> Human CS Dashboard -> SupportCases/Escalations Tables`
- **Branch E: Admin Operations**
  `Admin Dashboard -> Routing Configuration -> Audit Access`

## ☁️ AWS Architecture Deployment (`lambda_deployment/`)

The production deployment assumes an AWS-centered stack:
- **Amazon Bedrock**: LLM provider for all agents.
- **LangChain / LangGraph**: Agent orchestration framework.
- **AWS Lambda**: Serverless execution for API endpoints, Agents, and MCP servers.
- **Amazon API Gateway**: Exposes Lambda functions to the frontends.
- **Amazon DynamoDB**: NoSQL data storage.

**How Lambda Deployment works:**
When a feature (e.g., `order_tracking_agent`) is finished in the `backend/` folder locally, it is wrapped in an AWS Lambda handler (`lambda_function.py`), bundled with its dependencies (`requirements.txt`), and placed in the `lambda_deployment/agents/order_tracking_agent/` directory to be deployed.