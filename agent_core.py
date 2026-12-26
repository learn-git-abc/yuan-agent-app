import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_tavily import TavilySearch
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from RAG import kb_tool

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

llm = ChatOpenAI(
    model = "deepseek-flash",
    base_url = "https://api.deepseek.com",
    api_key = os.getenv("LLM_API_KEY"),
)

search = TavilySearch(max_results = 3)
agent = create_agent(
    model = llm,
    tools = [search, kb_tool],
    system_prompt = "你是一个智能助手，实时信息用检索工具查，文档相关问题用知识库工具查，不要编造。",
    checkpointer = InMemorySaver(),
)