from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from agent_core import agent

app = FastAPI()

class ChatRequest(BaseModel):
    question: str = Field(..., min_length = 1, description = "用户问题")
    thread_id: str = Field("yuan-1", description = "对话编号")


class ChatResponse(BaseModel):
    answer: str


@app.get("/")
def home():
    return {"message": "袁总的AI助手后端已启动"}


@app.post("/chat", response_model = ChatResponse)
def chat(req: ChatRequest):
    try:
        result = agent.invoke(
            {"messages": [{"role": "user", "content": req.question}]},
            config = {"configurable": {"thread_id": req.thread_id}},

        ) 
    except Exception:
        raise HTTPException(status_code = 503, detail = "助手暂时忙不过来，请稍后再试！")
    return {"answer": result["messages"][-1].content}