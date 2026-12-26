import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel,Field
from langchain_openai import ChatOpenAI
from langchain_tavily import TavilySearch
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from RAG import kb_tool

load_dotenv(override=True)

llm = ChatOpenAI(
    model = "deepseek-flash",
    base_url = "https://api.deepseek.com",
    api_key = os.getenv("LLM_API_KEY"),
)
search = TavilySearch(max_results = 3)
agent = create_agent(
    model = llm,
    tools = [search, kb_tool],
    system_prompt = "你是一个智能助手。实时信息用搜索工具查，文档相关问题用知识库工具查，不要编造。",
    checkpointer = InMemorySaver(),
)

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