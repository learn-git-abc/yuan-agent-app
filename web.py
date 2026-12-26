import gradio as gr
from app import agent

def chat(message, history):
    result = agent.invoke(
        {"messages":[{"role": "user", "content": message}]},
        config = {"configurable": {"thread_id": "yuan-1"}},

    )
    return result["messages"][-1].content

gr.ChatInterface(fn = chat, title = "袁总的AI助手").launch()