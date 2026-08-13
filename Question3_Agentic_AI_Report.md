# Question 3: Agentic AI System - Final Report & Documentation

## Executive Summary

This report documents the design, theoretical investigation, architecture implementation, prototype demonstration, and quality assurance framework for an **Autonomous Multi-Agent Customer Service & Staff Operations System**. 

The system leverages **LangChain**, **LangGraph**, **SQLite**, **FastAPI**, and a modern **React + Vite** frontend matching the minimalist VestraS design aesthetic. It features dual-sided agentic capabilities: an end-user **Customer Support Agent** for automated problem resolution and human escalation, alongside a **Staff AI Co-Pilot Agent** for back-office decision execution.

---

## Part 1: Investigation on Agentic AI

### 1.1 Core Components of Agentic AI Systems

Modern Agentic AI architectures move beyond simple single-turn prompt-response LLMs by introducing five fundamental components:

```text
               ┌────────────────────────────────────────┐
               │         Perception / Ingress           │
               │   (REST APIs, User Prompts, Events)    │
               └───────────────────┬────────────────────┘
                                   │
                                   ▼
┌──────────────────────────────────────────────────────────────────────┐
│                         Brain & Reasoning                            │
│           (LLM Orchestration, Intent Classification, ReAct Loop)     │
└──────────────┬───────────────────┬───────────────────┬───────────────┘
               │                   │                   │
               ▼                   ▼                   ▼
┌──────────────────────┐ ┌───────────────────┐ ┌──────────────────────┐
│     Memory Layer     │ │    Tools & MCP    │ │   Action & Response  │
│  (Thread Checkpoints,│ │ (SQLite DB CRUD,  │ │  (Conversational Text│
│  SQLite Persistence) │ │   Status Update)  │ │  & UI State Sync)    │
└──────────────────────┘ └───────────────────┘ └──────────────────────┘
```

1. **Perception / Ingress**: Captures environment inputs (user prompt, order context, authentication role, case state) and feeds them into the system.
2. **Brain & Reasoning**: Powered by LLM models (`gpt-4o` / Bedrock) executing a Reasoning-and-Acting (ReAct) cycle. It decomposes complex user requests into structured tool calls and multi-turn planning.
3. **Memory Systems**:
   - **Short-Term Memory**: Conversation thread checkpoints managed via LangGraph's `InMemorySaver`.
   - **Long-Term Memory**: Relational state stored in SQLite (`users`, `orders`, `refunds`, `support_cases`, `chat_history`).
4. **Tools & Environment Adapters**: Python function wrappers decorated with `@tool` that provide grounding and allow agents to perform deterministic side effects in external systems (SQL database queries, transaction updates, case creations).
5. **Action & Response Generation**: Translates tool execution outputs into natural language conversational responses for end users or structured actions for staff.

### 1.2 Key Characteristics of Agentic Systems

- **Autonomous Tool Selection**: The agent autonomously determines *which* tool to call, *what arguments* to extract from natural language, and *when* to sequence multiple tools.
- **Grounding & Accuracy**: Rather than hallucinating order details or refund statuses, the agent relies strictly on deterministic tool outputs returned from SQLite.
- **Adaptability & Exception Handling**: Evaluates tool response messages (e.g. *"Order cannot be cancelled because it has already shipped"*) and dynamically adjusts its conversational explanation or offers alternative solutions (e.g. requesting a refund instead).
- **Multi-Agent Collaboration**: Distributes responsibilities across specialized agents (Customer Router, Order Specialist, Refund Specialist, Escalation Specialist, Staff Co-Pilot) rather than overloading a single monolithic prompt.
- **Human-in-the-Loop (HITL) Integration**: Gracefully hands off out-of-policy edge cases to human staff, while providing staff with an internal AI Co-Pilot agent to execute decisions.

---

## Part 2: Thought Process & System Implementation Flow

### 2.1 Architectural Hierarchy

The codebase is organized into clean, modular layers:

1. **Presentation Layer (`frontend/`)**: React + Vite application adhering to modern UI standards (light slate theme, pill navigation, responsive cards, transcript modals).
2. **API Ingress & Gateway (`backend/server.py`)**: FastAPI REST endpoints handling authentication, CORS, customer AI streaming, and staff co-pilot requests.
3. **AI Agent Layer (`backend/agents/`)**:
   - `build_customer_agent`: Customer orchestrator routing intent to specialized tools/subagents.
   - `get_staff_copilot_agent`: Staff Co-Pilot interpreting back-office natural language instructions.
4. **Tool Layer (`backend/tools/`)**:
   - [order_tracking.py](file:///c:/Users/Lucius/Documents/Project/Customer_Service_Agent/Customer_Service_Agents/backend/tools/order_tracking.py): Status lookup by `order_id` with ownership validation.
   - [cancel_order.py](file:///c:/Users/Lucius/Documents/Project/Customer_Service_Agent/Customer_Service_Agents/backend/tools/cancel_order.py): Status checks & cancellation updates for `packaged` orders.
   - [refund.py](file:///c:/Users/Lucius/Documents/Project/Customer_Service_Agent/Customer_Service_Agents/backend/tools/refund.py): Atomic SQL transactions for `shipped` order refunds.
   - [escalation.py](file:///c:/Users/Lucius/Documents/Project/Customer_Service_Agent/Customer_Service_Agents/backend/tools/escalation.py): Ticket creation and transcript logging.
   - [staff_actions.py](file:///c:/Users/Lucius/Documents/Project/Customer_Service_Agent/Customer_Service_Agents/backend/tools/staff_actions.py): `staff_review_refund` (unified approval/rejection tool), `staff_resolve_case`, and `staff_post_message`.
5. **Persistence Layer (`backend/database/`)**: [db.py](file:///c:/Users/Lucius/Documents/Project/Customer_Service_Agent/Customer_Service_Agents/backend/database/db.py) connection helper and SQLite `customer_service.db` database.

### 2.2 End-to-End Implementation Flow

```
[ Customer Prompt: "Cancel order 001" ]
                    │
                    ▼
          FastAPI /api/customer/chat
                    │
                    ▼
          Customer Agent (Orchestrator)
                    │
                    ▼
     Executes cancel_order Tool
                    │
                    ▼
┌───────────────────────────────────────┐
│ SQLite Database Transaction Check     │
│ 1. Verify owner == 'lucius'           │
│ 2. Check status == 'packaged'         │
│ 3. UPDATE orders SET status=cancelled │
└───────────────────┬───────────────────┘
                    │
                    ▼
          Agent Formats Response
                    │
                    ▼
 React UI Updates Order Badge & Chat Bubble
```

---

## Part 3: Quality Assurance & Test Case Strategy

To assure system quality, accuracy, and security, we implemented a multi-tiered testing framework covering unit tool execution, authorization security, and multi-turn agent trajectories.

### 3.1 Test Case Matrix

| Test Category | Target Function / Tool | Input Test Scenario | Expected Result | Pass/Fail |
| :--- | :--- | :--- | :--- | :---: |
| **Tool Unit Test** | `check_order_status` | `order_id="001", username="lucius"` | Returns status `packaged` and arrival `7 days`. | **PASS** |
| **Security / Auth** | `check_order_status` | `order_id="001", username="jesslyn"` | Rejects with *"You do not have an order with ID: 001"*. | **PASS** |
| **Business Logic** | `cancel_order` | Order status `shipped` | Rejects cancellation: *"cannot be cancelled because it has already been shipped"*. | **PASS** |
| **State Mutation** | `cancel_order` | Order status `packaged` | Sets status to `cancelled` and commits SQL transaction. | **PASS** |
| **Atomic Transaction**| `request_refund` | Order status `shipped` | Updates order to `refund` and inserts record into `refunds`. | **PASS** |
| **Escalation Flow**| `escalate_support_case` | Customer requests human | Inserts ticket into `support_cases` and logs message into `chat_history`. | **PASS** |
| **Staff Tool** | `staff_review_refund` | `decision="APPROVE", order_id="002"` | Updates order to `refund`, refund status to `approved`, case to `RESOLVED`. | **PASS** |
| **Staff AI Trajectory**| `Staff AI Co-Pilot` | *"Reject refund for order 001 under case..."* | Staff Co-Pilot calls `staff_review_refund(decision="REJECT")` and resolves ticket. | **PASS** |

### 3.2 Automated Test Execution Scripts

1. **Backend Database Tools Verification** ([verify_sqlite_tools.py](file:///c:/Users/Lucius/Documents/Project/Customer_Service_Agent/Customer_Service_Agents/backend/scripts/verify_sqlite_tools.py)): Tests tool primitives, normalized zero-padded order ID matching, and authorization checks.
2. **Escalation & Staff Co-Pilot Trajectory Verification** ([verify_escalation_and_staff.py](file:///c:/Users/Lucius/Documents/Project/Customer_Service_Agent/Customer_Service_Agents/backend/scripts/verify_escalation_and_staff.py)): Tests end-to-end ticket escalation, transcript logging, and Staff Agent natural language instruction execution.

---

## Prototype Access Instructions

- **FastAPI Server**: `python backend/server.py` (`http://127.0.0.1:8000`)
- **React + Vite Frontend**: `cd frontend && npm run dev` (`http://localhost:5173/`)
- **Customer Demo Login**: Username `lucius` | Password `123`
- **Staff Demo Login**: Username `staff` | Password `staff123`
