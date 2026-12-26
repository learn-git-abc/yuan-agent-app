# 袁总的AI助手
一个能联网查资料、能记住对话的AI Agent 聊天应用。

## 功能
- 上网搜索实时信息（天气、新闻等）
- 多轮对话记忆（上下文记忆）
- FastAPI 接口 + Gradio 聊天网页，两个入口共用一个 Agent

## 技术
- Python
- LangChain
- DeepSeek
- Tavily
- FastAPI
- Gradio

## 运行
1、安装依赖：pip install -r requirements.txt

2、在项目上一层建：.env文件，填入:LLM_API_KEY 和 TAVILY_API_KEY

3、启动网页：python web.py ，打开 http://127.0.0.1:7860 即可

4、启动接口：uvicorn app:app --reload ，打开 http://127.0.0.1:8000/docs 即可