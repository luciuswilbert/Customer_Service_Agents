import os
import sys
import uuid
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv, find_dotenv

# Load .env file
load_dotenv(find_dotenv())

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent
if str(backend_dir) not in sys.path:
    sys.path.append(str(backend_dir))

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from langchain.messages import HumanMessage

from database.db import get_connection
from agents.order_tracking import get_agent as get_order_tracking_agent
from agents.cancel_order import get_agent as get_cancel_order_agent
from agents.refund import get_agent as get_refund_agent
from agents.staff_copilot import get_agent as get_staff_copilot_agent

from tools.order_tracking import check_order_status
from tools.cancel_order import cancel_order
from tools.refund import request_refund
from tools.escalation import escalate_support_case
from tools.staff_actions import staff_review_refund, staff_resolve_case, staff_post_message
from langchain.tools import tool
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver

app = FastAPI(title="Customer Service Multi-Agent API", version="1.0")

# Enable CORS for React frontend (Vite default port 5173)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Shared in-memory checkpointers & subagents
order_subagent = get_order_tracking_agent(tools=[check_order_status])
cancel_subagent = get_cancel_order_agent(tools=[cancel_order])
refund_subagent = get_refund_agent(tools=[request_refund])
staff_agent = get_staff_copilot_agent(tools=[staff_review_refund, staff_resolve_case, staff_post_message])

# Pydantic Schemas
class LoginRequest(BaseModel):
    username: str
    password: str

class CustomerChatRequest(BaseModel):
    username: str
    message: str
    thread_id: Optional[str] = None

class StaffCopilotRequest(BaseModel):
    staff_username: str
    message: str
    thread_id: Optional[str] = None

class StaffActionRequest(BaseModel):
    case_id: str
    order_id: str
    staff_username: str
    decision: str  # APPROVE or REJECT
    reason_or_note: str

# Global shared checkpointer & agent cache to preserve multi-turn thread memory across HTTP requests
customer_checkpointer = InMemorySaver()
customer_agents_cache = {}

def get_customer_agent(username: str):
    if username in customer_agents_cache:
        return customer_agents_cache[username]

    @tool
    def check_order_status_tool(order_id: str) -> str:
        """Look up order status and expected arrival date by order ID for the logged-in customer."""
        return check_order_status.invoke({"order_id": order_id, "username": username})

    @tool
    def cancel_order_tool(order_id: str) -> str:
        """Cancel an order by order ID. Only packaged orders can be cancelled; shipped orders cannot."""
        return cancel_order.invoke({"order_id": order_id, "username": username})

    @tool
    def request_refund_tool(order_id: str, reason: str) -> str:
        """Request a refund for an order by order ID and reason. Only shipped orders are eligible for refunds."""
        return request_refund.invoke({"order_id": order_id, "username": username, "reason": reason})

    @tool
    def escalate_tool(intent: str, summary: str, initial_message: str = "") -> str:
        """Call this tool when the customer wants to escalate an issue, speak to human support, or express strong complaint."""
        return escalate_support_case.invoke({
            "username": username,
            "intent": intent,
            "summary": summary,
            "initial_message": initial_message
        })

    agent = create_agent(
        model="gpt-4o",
        tools=[check_order_status_tool, cancel_order_tool, request_refund_tool, escalate_tool],
        checkpointer=customer_checkpointer,
        system_prompt=(
            f"You are a helpful e-commerce customer service assistant. The currently logged-in customer is '{username}'.\n\n"
            "INSTRUCTIONS:\n"
            "1. ORDER STATUS: When asked to check an order status, ask for the order ID if not provided, then call `check_order_status_tool`.\n"
            "2. ORDER CANCELLATION: When asked to cancel an order, ask for the order ID if not provided, then call `cancel_order_tool`.\n"
            "3. REFUND REQUEST: When the customer requests a refund for an order:\n"
            "   - If order ID is missing, ask for the order ID.\n"
            "   - If reason is missing, ask for the reason.\n"
            "   - As soon as BOTH order ID and reason are known (from current or previous messages in this conversation history), IMMEDIATELY call `request_refund_tool(order_id=..., reason=...)`.\n"
            "4. ESCALATION TO HUMAN:\n"
            "   - When the customer asks for human support, requests escalation, or has an unresolvable complaint:\n"
            "   - Check if the customer has provided an Order ID AND a clear description of the issue.\n"
            "   - If ANY details are missing (e.g. no order ID or no issue description provided yet), DO NOT call escalate_tool immediately. Ask the customer politely to provide their Order ID and a description of the issue FIRST so our staff team has full context.\n"
            "   - Only call `escalate_tool` once Order ID and issue details are available.\n"
            "   - CRITICAL FOR ESCALATION: The `summary` argument MUST explicitly mention the order ID in the format 'Customer order [ID] ...' (e.g. 'Customer order 002 arrived defective and customer requests human review'). Never write a vague summary without the order ID.\n\n"
            "CRITICAL: Always remember order IDs, reasons, and facts mentioned earlier in the conversation history."
        )
    )



    customer_agents_cache[username] = agent
    return agent


# --- ROUTES ---

@app.post("/api/auth/login")
def login(req: LoginRequest):
    username = req.username.strip()
    password = req.password.strip()

    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT username, password, role FROM users WHERE LOWER(username) = LOWER(?)", (username,))
        row = cursor.fetchone()
        conn.close()

        if row and row["password"] == password:
            return {"status": "success", "username": row["username"], "role": row["role"]}
        else:
            raise HTTPException(status_code=401, detail="Invalid username or password")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/customer/orders/{username}")
def get_user_orders(username: str):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM orders WHERE LOWER(username) = LOWER(?)", (username.strip(),))
        rows = cursor.fetchall()
        conn.close()

        orders = [dict(r) for r in rows]
        return {"orders": orders}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/customer/cases/{username}")
def get_customer_cases(username: str):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM support_cases WHERE LOWER(username) = LOWER(?) ORDER BY created_at DESC",
            (username.strip(),)
        )
        cases = [dict(r) for r in cursor.fetchall()]

        for case in cases:
            cursor.execute(
                "SELECT sender, content, timestamp FROM chat_history WHERE case_id = ? ORDER BY message_id ASC",
                (case["case_id"],)
            )
            case["messages"] = [dict(r) for r in cursor.fetchall()]

        conn.close()
        return {"cases": cases}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/customer/chat")
def customer_chat(req: CustomerChatRequest):
    thread_id = req.thread_id or str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    agent = get_customer_agent(req.username)


    try:
        response = agent.invoke({"messages": [HumanMessage(content=req.message)]}, config=config)
        reply = response["messages"][-1].content
        return {"reply": reply, "thread_id": thread_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/staff/cases")
def get_staff_cases():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM support_cases ORDER BY created_at DESC")
        rows = cursor.fetchall()
        conn.close()

        cases = [dict(r) for r in rows]
        return {"cases": cases}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/staff/cases/{case_id}/history")
def get_case_history(case_id: str):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM chat_history WHERE case_id = ? ORDER BY message_id ASC", (case_id.strip(),))
        rows = cursor.fetchall()
        conn.close()

        history = [dict(r) for r in rows]
        return {"case_id": case_id, "history": history}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/staff/copilot")
def staff_copilot(req: StaffCopilotRequest):
    thread_id = req.thread_id or str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    prompt = f"Staff user '{req.staff_username}': {req.message}"

    try:
        response = staff_agent.invoke({"messages": [HumanMessage(content=prompt)]}, config=config)
        reply = response["messages"][-1].content
        return {"reply": reply, "thread_id": thread_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/staff/action")
def staff_action(req: StaffActionRequest):
    try:
        res = staff_review_refund.invoke({
            "case_id": req.case_id,
            "order_id": req.order_id,
            "staff_username": req.staff_username,
            "decision": req.decision,
            "reason_or_note": req.reason_or_note
        })
        return {"result": res}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
