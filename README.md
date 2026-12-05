# E-Commerce Customer Service & Staff Co-Pilot Agentic AI System

An autonomous, dual-sided Agentic AI system built with **LangChain**, **LangGraph**, **FastAPI**, **SQLite**, and **React + Vite**. It features an end-user **Customer Support Agent** for order tracking, cancellations, refund requests, and human escalation, alongside a back-office **Staff AI Co-Pilot Agent** for natural-language decision execution.

**Stack:** LangChain + LangGraph agents (OpenAI GPT-4o) · FastAPI · SQLite · React + Vite · Pytest

> Part of my portfolio: **[luciuswilbert.github.io](https://luciuswilbert.github.io/)**

---

## 🌟 Core System Features

### 👤 Customer Portal
- **My Orders** — View all orders with real-time status badges (Packaged / Shipped / Cancelled / Refund) and refund decision outcome (Approved / Rejected).
- **AI Support Chat** — Conversational AI agent handling:
  - Order status lookup
  - Order cancellation (packaged orders only)
  - Refund requests (shipped orders only)
  - Human escalation to support staff
- **My Cases** — View all escalated support cases, expand full message threads, and see staff replies in real time. Unresolved cases with staff activity show a 🔔 notification badge.

### 🛡️ Staff Dashboard
- **Escalated Tickets Queue** — Browse all open and resolved customer support cases.
- **Transcript Inspector** — View the full customer ↔ staff message thread per case.
- **Quick Refund Actions** — One-click Approve / Reject buttons auto-scoped to the selected case's order.
- **Staff AI Co-Pilot** — Select any case and type plain English instructions (e.g. *"Approve the refund — defect confirmed"*). The Co-Pilot automatically injects the case ID, order ID, and customer name into the command — no typing of IDs required.

---

## 🏗️ Architecture & Directory Structure

```text
Customer_Service_Agents/
├── backend/
│   ├── agents/            # Specialized LangChain / LangGraph Agent definitions
│   │   ├── order_tracking.py
│   │   ├── cancel_order.py
│   │   ├── refund.py
│   │   └── staff_copilot.py
│   ├── database/          # SQLite connection helper & self-contained seed script
│   │   ├── db.py
│   │   ├── init_db.py     # ← Edit SEED_USERS / SEED_ORDERS here to change demo data
│   │   └── customer_service.db
│   ├── tools/             # Deterministic Python @tool wrappers for SQLite DB CRUD
│   │   ├── order_tracking.py
│   │   ├── cancel_order.py
│   │   ├── refund.py
│   │   ├── escalation.py
│   │   └── staff_actions.py
│   ├── tests/             # Automated Pytest quality assurance test suite
│   │   └── test_agentic_system.py
│   ├── scripts/           # Imperative verification scripts
│   │   ├── verify_sqlite_tools.py
│   │   └── verify_escalation_and_staff.py
│   └── server.py          # FastAPI REST Gateway & Agent Cache
├── frontend/              # React + Vite UI application
│   ├── src/
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── components/
│   │       ├── LoginModal.jsx       # Demo quick login (lucius / jesslyn / staff)
│   │       ├── CustomerOrders.jsx   # My Orders tab with refund status badges
│   │       ├── CustomerChat.jsx     # AI Support Chat with persistent session memory
│   │       ├── CustomerCases.jsx    # My Cases tab — view staff replies & case status
│   │       └── StaffDashboard.jsx   # Staff ticket queue, transcript viewer & Co-Pilot
│   └── package.json
├── DOCUMENTATION.md       # Comprehensive research, architecture & QA report
├── requirements.txt       # Python dependencies
└── README.md
```

---

## 🚀 Quick Start Instructions

### 1. Backend Setup & Startup

1. **Activate Virtual Environment**:
   ```bash
   # Windows (PowerShell)
   .\venv\Scripts\Activate.ps1
   ```

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Environment Variables**:
   Ensure `.env` contains your OpenAI API key:
   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   ```

4. **Initialize / Reset Database**:
   ```bash
   python backend/database/init_db.py
   ```
   > Seed data (users & orders) is hardcoded directly in `init_db.py` under `SEED_USERS` and `SEED_ORDERS`. Edit there to change demo data — no txt files needed.

5. **Start FastAPI Backend Server**:
   ```bash
   python backend/server.py
   ```
   The backend API will run at `http://127.0.0.1:8000`.

---

### 2. Frontend Setup & Startup

```bash
cd frontend
npm install
npm run dev
```
Access the web interface at `http://localhost:5173`.

---

## 🧪 Quality Assurance & Automated Testing

```bash
# Run all 8 pytest tests from project root
python -m pytest backend/tests/test_agentic_system.py
```

Tests cover: tool primitives, authorization boundaries, DB state mutations, escalation ticket creation, and Staff Co-Pilot agent trajectory execution.

---

## 🔑 Demo Credentials

| Account | Username | Password | Role |
|---|---|---|---|
| Customer 1 | `lucius` | `123` | Customer |
| Customer 2 | `jesslyn` | `123` | Customer |
| Staff | `staff` | `staff123` | Staff |

---

## 📋 Demo Test Scenarios

### As `lucius` (Customer)
| Step | Action | Expected |
|---|---|---|
| 1 | Chat: *"Cancel order 001"* | Agent cancels packaged order, badge → CANCELLED |
| 2 | Chat: *"I want a refund for order 002, the item was defective"* | Agent submits refund request |
| 3 | Chat: *"I need to speak to someone about order 002"* | Agent escalates, creates case |
| 4 | Go to **My Cases** tab | See case status + staff reply thread |

### As `staff` (Staff)
| Step | Action | Expected |
|---|---|---|
| 1 | Click an escalated case | Transcript loads, Co-Pilot activates for that case |
| 2 | Type: *"Approve the refund — defect confirmed"* | Co-Pilot auto-injects context, executes decision |
| 3 | Refresh queue | Case shows RESOLVED |