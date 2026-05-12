from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import sys
import asyncio
from dotenv import load_dotenv

# Ensure backend paths are reachable
sys.path.append(os.path.abspath(os.path.dirname(__file__)))
from backend.agents.supervisor_router.router import supervisor_agent
from langchain_core.messages import HumanMessage

load_dotenv()

app = FastAPI()

# Add CORS middleware to allow Vite frontend to communicate
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str
    email: str = "N/A" # Simulating the logged-in user

@app.get("/")
def root():
    return {"status": "online", "service": "Customer Service AI Backend"}

@app.post("/api/chat")
async def chat(req: ChatRequest):
    """
    Primary chat endpoint for the custom frontend.
    Routes incoming customer queries to the Supervisor Agent.
    """
    try:
        # Ensure ProactorEventLoop for async subagents on Windows
        if sys.platform == "win32":
            if not isinstance(asyncio.get_event_loop_policy(), asyncio.WindowsProactorEventLoopPolicy):
                asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
                
        # Currently, the order_tracking_agent only accepts the raw query string and fetches directly via order_id.
        # But we pass the email context to the supervisor in case future tools need it.
        config = {
            "configurable": {
                "user_email": req.email,
                "thread_id": "user_session_1" # Hardcoded for now, normally dynamically generated
            }
        }
        
        # Invoke supervisor agent
        response = await supervisor_agent.ainvoke(
            {"messages": [HumanMessage(content=req.message)]},
            config=config
        )
        
        # Extract final response from list of messages
        reply = response["messages"][-1].content
        return {"reply": reply}
        
    except Exception as e:
        print(f"Error in chat endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
