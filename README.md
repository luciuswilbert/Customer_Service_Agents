# E-Commerce Customer Service & Staff Co-Pilot Agentic AI System

An autonomous, dual-sided Agentic AI system built with **LangChain**, **LangGraph**, **FastAPI**, **SQLite**, and **React + Vite**. It features an end-user **Customer Support Agent** for order tracking, cancellations, refund requests, and human escalation, alongside a back-office **Staff AI Co-Pilot Agent** for natural-language decision execution.

---

## 🌟 Core System Features

- **End-User Customer Support Agent**:
  - **Order Tracking**: Queries real-time status and expected arrival date by order ID.
  - **Order Cancellation**: Validates status and allows cancellation of `packaged` orders.
  - **Refund Requests**: Handles refund submissions for `shipped` orders with reason capture.
  - **Human Escalation**: Escalates complex complaints to human staff, logging full chat transcripts.
  - **Authorization Guard**: Validates customer ownership so users cannot inspect or modify other customers' orders.
- **Staff AI Co-Pilot Agent**:
  - **Natural Language Decision Execution**: Back-office staff can instruct the AI (e.g. *"Approve refund for order 002 under case CASE-101"*) to perform atomic database updates.
  - **Case & Transcript Review**: Displays escalated cases with transcript history.
- **Modern UI & REST API Gateway**:
  - **FastAPI**: REST endpoints for authentication, order queries, chat streaming, and staff actions.
  - **React + Vite Frontend**: Clean light-slate dashboard matching the minimalist VestraS design aesthetic with pill navigation, order status badges, chat interface, and modal drawer history.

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
│   ├── database/          # SQLite connection helper, database init & seed scripts
│   │   ├── db.py
│   │   ├── init_db.py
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
│   │   └── components/    # CustomerChat, CustomerOrders, StaffDashboard, LoginModal
│   └── package.json
├── Question3_Agentic_AI_Report.md  # Comprehensive research, architecture & QA report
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

5. **Start FastAPI Backend Server**:
   ```bash
   python backend/server.py
   ```
   The backend API will run on `http://127.0.0.1:8000`.

---

### 2. Frontend Setup & Startup

1. **Navigate to `frontend/` directory**:
   ```bash
   cd frontend
   ```

2. **Install Node.js Dependencies & Run Dev Server**:
   ```bash
   npm install
   npm run dev
   ```
   Access the web interface at `http://localhost:5173`.

---

## 🧪 Quality Assurance & Automated Testing

The project includes an automated **Pytest** test suite verifying tool primitives, authorization boundaries, database state mutations, escalation ticket creations, and Staff Co-Pilot agent trajectories.

```bash
# Run pytest suite from project root
python -m pytest backend/tests/test_agentic_system.py
```

### Credentials for Demo Testing

- **Customer Demo User**: Username: `lucius` | Password: `123`
- **Customer 2 Demo User**: Username: `jesslyn` | Password: `123`
- **Staff Operations User**: Username: `staff` | Password: `staff123`