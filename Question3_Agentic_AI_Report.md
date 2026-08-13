# Question 3: Agentic AI System - Final Report & Documentation

## Executive Summary

This report documents the theoretical investigation, architectural design, implementation flow, prototype demonstration, and quality assurance framework for an **Autonomous Multi-Agent Customer Service & Staff Operations System**. 

The system leverages **LangChain**, **LangGraph**, **SQLite**, **FastAPI**, and a modern **React + Vite** frontend matching the minimalist VestraS design aesthetic. It features dual-sided agentic capabilities: an end-user **Customer Support Agent** for automated problem resolution and human escalation, alongside a **Staff AI Co-Pilot Agent** for back-office decision execution.

---

## Part 1: Investigation on Agentic AI

### 1.1 Comparative Analysis: Agentic AI vs. Traditional Systems

Traditional conversational AI relies either on rigid, hardcoded decision trees or single-turn LLMs that respond strictly based on static training weights without environmental interaction. Agentic AI represents a paradigm shift by combining reasoning with autonomous execution capability.

| Feature / Dimension | Traditional Chatbots (Rule-Based) | Single-Turn LLMs (Stateless) | Agentic AI Systems (Our Architecture) |
| :--- | :--- | :--- | :--- |
| **Control Flow** | Hardcoded `if/else` logic trees | Open-ended prompt-in, text-out | Autonomous ReAct (Reason + Act) loop |
| **Environment Interaction** | Fixed, statically mapped API endpoints | None (isolated text generation) | Dynamic tool selection & SQL state mutation |
| **Memory Management** | Session-bound slot filling | Limited to immediate context window | Checkpointed short-term & SQLite persistent long-term |
| **Accuracy & Grounding** | High consistency, zero adaptability | High risk of hallucination | Grounded via deterministic DB tool returns |
| **Handling Complex Edge Cases**| Rigid error messages / drops call | Invented/hallucinated answers | Dynamic replanning & Human-in-the-Loop handoff |

### 1.2 Five Core Components of Agentic AI

Modern Agentic AI architectures move beyond text generation by organizing around five fundamental subsystems:

```mermaid
graph TD
    Ingress["1. Perception / Ingress (REST API, User Prompts, Auth State)"] --> Brain
    subgraph Agentic Brain & Orchestration
        Brain["2. Brain & Reasoning Engine (ReAct Cycle, Intent Parsing)"]
        Memory["3. Memory Layer (LangGraph Thread Checkpoints, SQLite DB)"]
        Tools["4. Tools & Environment Adapters (SQLite CRUD, Escalation)"]
        Brain <--> Memory
        Brain <--> Tools
    end
    Brain --> Action["5. Action & Response Generation (Conversational Text & UI State)"]
```

1. **Perception / Ingress**: Captures user inputs, session metadata, authentication roles, and current case state from the external environment via FastAPI REST endpoints.
2. **Brain & Reasoning Engine**: Powered by LLM models (`gpt-4o`) executing a Reasoning-and-Acting (ReAct) loop. The LLM breaks down natural language requests into structured tool selection and multi-turn planning.
3. **Memory Systems**:
   - **Short-Term Memory**: Conversation thread checkpoints managed via LangGraph's `InMemorySaver`, preserving parameters (`order_id`, refund reasons) across dialog turns.
   - **Long-Term Memory**: Relational state persisted in SQLite database tables (`users`, `orders`, `refunds`, `support_cases`, `chat_history`).
4. **Tools & Environment Adapters**: Deterministic Python functions decorated with `@tool`. Tools give the agent "hands" to perform side effects in external databases (order lookups, status updates, atomic transaction commits).
5. **Action & Response Generation**: Synthesizes structured tool execution outputs into concise, human-friendly conversational responses for customers or actionable UI state triggers for staff.

### 1.3 Key Characteristics of Agentic Systems

- **Autonomous Tool Selection**: The agent dynamically decides *which* tool to call, *what arguments* to extract, and *how to sequence* multi-step execution.
- **Grounding & Deterministic Accuracy**: Rather than guessing or hallucinating order statuses, the agent relies strictly on deterministic return values from SQLite queries.
- **Adaptability & Exception Handling**: Evaluates tool returns (e.g. *"Order 002 cannot be cancelled because it has already shipped"*) and automatically pivots to offer eligible alternatives (e.g., requesting a refund).
- **Multi-Agent Specialization**: Separates customer-facing conversational reasoning from internal back-office staff co-pilot decision execution.
- **Human-in-the-Loop (HITL) Integration**: Smoothly escalates out-of-policy edge cases to human staff, attaching complete chat transcripts and case metadata.

---

## Part 2: Thought Process & System Implementation Flow

### 2.1 Architectural Hierarchy

The codebase is organized into clean, decoupled operational layers:

```text
Customer_Service_Agents/
├── backend/
│   ├── agents/            # LangChain/LangGraph Agent definitions
│   │   ├── order_tracking.py
│   │   ├── cancel_order.py
│   │   ├── refund.py
│   │   └── staff_copilot.py
│   ├── database/          # SQLite schema, connection helper & seed script
│   │   ├── db.py
│   │   ├── init_db.py
│   │   └── customer_service.db
│   ├── tools/             # Deterministic @tool wrappers interacting with SQLite
│   │   ├── order_tracking.py
│   │   ├── cancel_order.py
│   │   ├── refund.py
│   │   ├── escalation.py
│   │   └── staff_actions.py
│   ├── tests/             # Automated Pytest suite
│   │   └── test_agentic_system.py
│   └── server.py          # FastAPI REST Gateway & Agent Cache
└── frontend/              # React + Vite UI matching VestraS design aesthetic
    └── src/
        ├── App.jsx
        └── components/    # StaffDashboard, CustomerChat, CustomerOrders
```

### 2.2 End-to-End Execution Flows

#### Customer Cancellation Flow
```mermaid
sequenceDiagram
    autonumber
    actor Customer
    participant UI as React Frontend
    participant API as FastAPI Gateway
    participant Agent as Customer Agent (LangGraph)
    participant Tool as cancel_order Tool
    participant DB as SQLite Database

    Customer->>UI: Types "Please cancel order 001"
    UI->>API: POST /api/customer/chat (username, message, thread_id)
    API->>Agent: Agent.invoke(messages, thread_config)
    Agent->>Agent: ReAct Loop: Identifies intent & extracts order_id="001"
    Agent->>Tool: cancel_order_tool(order_id="001", username="lucius")
    Tool->>DB: Check ownership & status ("packaged")
    Tool->>DB: UPDATE orders SET status='cancelled' WHERE order_id='001'
    DB-->>Tool: Transaction Committed
    Tool-->>Agent: "Order 001 successfully cancelled."
    Agent-->>API: Natural language response
    API-->>UI: JSON { reply, thread_id }
    UI-->>Customer: Renders Chat bubble & updates Order Status badge to CANCELLED
```

#### Human Escalation & Staff AI Co-Pilot Flow
```mermaid
sequenceDiagram
    autonumber
    actor Customer
    actor Staff
    participant CustomerUI as Customer React UI
    participant Agent as Customer Agent
    participant EscTool as escalate_support_case Tool
    participant DB as SQLite DB
    participant StaffAgent as Staff AI Co-Pilot Agent
    participant StaffUI as Staff Dashboard UI

    Customer->>CustomerUI: "Escalate order 002 defect to human"
    CustomerUI->>Agent: Prompt with order details & complaint
    Agent->>EscTool: escalate_support_case(username, intent, summary, initial_message)
    EscTool->>DB: INSERT INTO support_cases & chat_history
    EscTool-->>CustomerUI: "Case CASE-8F92A1 escalated to human support."
    
    Staff->>StaffUI: Opens Staff Dashboard
    StaffUI->>DB: GET /api/staff/cases (Renders open cases)
    Staff->>StaffUI: Prompt Co-Pilot: "Approve refund for order 002 under case CASE-8F92A1"
    StaffUI->>StaffAgent: POST /api/staff/copilot
    StaffAgent->>DB: Executes staff_review_refund(decision="APPROVE")
    DB-->>StaffUI: Order -> 'refund', Refund -> 'approved', Case -> 'RESOLVED'
```

---

## Part 3: Quality Assurance & Test Case Strategy

To assure quality, accuracy, data integrity, and security, we implemented a 4-tier verification framework spanning Pydantic schema validation, output string assertions, deterministic database state inspection, and agent trajectory testing.

### 3.1 Test Case Matrix

| Test ID | Category | Target Function / Tool | Input Test Scenario | Expected Result & Assertion | Pass/Fail |
| :---: | :--- | :--- | :--- | :--- | :---: |
| **TC-01** | **Unit Tool** | `check_order_status` | `order_id="001", username="lucius"` | Returns status `packaged` and expected arrival time. | **PASS** |
| **TC-02** | **Security/Auth**| `check_order_status` | `order_id="001", username="jesslyn"` | Rejects unauthorized access: *"You do not have an order..."*. | **PASS** |
| **TC-03** | **Business Logic**| `cancel_order` | Order status `shipped` (`002`) | Rejects cancellation: *"cannot be cancelled because it has already been shipped"*. | **PASS** |
| **TC-04** | **State Mutation**| `cancel_order` | Order status `packaged` (`001`) | **DB Assertion:** `orders` status updated to `cancelled`. | **PASS** |
| **TC-05** | **Atomic Trans.**| `request_refund` | Order status `shipped` (`002`) | **DB Assertion:** `orders` status -> `refund` & `refunds` record inserted. | **PASS** |
| **TC-06** | **Escalation** | `escalate_support_case` | Customer requests human | Inserts ticket into `support_cases` and logs message into `chat_history`. | **PASS** |
| **TC-07** | **Staff Action** | `staff_review_refund` | `decision="APPROVE", order_id="002"` | Updates order to `refund`, refund status to `approved`, case to `RESOLVED`. | **PASS** |
| **TC-08** | **Staff Trajectory**| `Staff AI Co-Pilot` | *"Approve refund for order 002 under case..."* | Staff Co-Pilot calls `staff_review_refund` and resolves ticket in SQLite. | **PASS** |

### 3.2 Verification Methodologies

1. **Pydantic Schema & Type Coercion**: FastAPI request models (`CustomerChatRequest`, `StaffActionRequest`) validate payload contracts before model invocation. Parameter normalizers sanitize string inputs (`"1"` -> `"001"`).
2. **Output String Assertion**: Validates key return tokens in natural language responses (`"successfully cancelled"`, `"packaged"`).
3. **Deterministic Database State Inspection**: After tool or agent execution, tests execute SQL queries (`SELECT status FROM orders WHERE order_id = '001'`) to verify true database mutations.
4. **LangGraph Trajectory Auditing**: Tests multi-turn conversation memory (`InMemorySaver`) and verifies that the agent selects appropriate tool tools when provided with complex prompts.

### 3.3 Automated Test Suite Execution

All 8 test cases are packaged into an automated `pytest` suite located at `backend/tests/test_agentic_system.py`.

```bash
# Run automated quality assurance suite
python -m pytest backend/tests/test_agentic_system.py
```

**Execution Output:**
```text
============================= test session starts =============================
platform win32 -- Python 3.12.6, pytest-9.0.3, pluggy-1.6.0
rootdir: C:\Users\Lucius\Documents\Project\Customer_Service_Agent\Customer_Service_Agents
collected 8 items

backend\tests\test_agentic_system.py ........                            [100%]

======================== 8 passed, 1 warning in 4.76s =========================
```

---

## Prototype Access Instructions

- **FastAPI Server**: `python backend/server.py` (`http://127.0.0.1:8000`)
- **React + Vite Frontend**: `cd frontend && npm run dev` (`http://localhost:5173/`)
- **Automated Test Suite**: `python -m pytest backend/tests/test_agentic_system.py`
- **Customer Demo Login**: Username `lucius` | Password `123`
- **Staff Demo Login**: Username `staff` | Password `staff123`
