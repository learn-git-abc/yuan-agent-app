import os
import gradio as gr
from agent_core import agent
from RAG import add_document
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))


def chat(message, history, request: gr.Request):
    thread_id = request.session_hash or "yuan-1"
    result = agent.invoke(
        {"messages" : [{"role": "user", "content": message}]},
        config = {"configurable": {"thread_id": thread_id}},

    )
    return result["messages"][-1].content



def upload(file):
    if file is None:
        return "请先选择文件"
    n = add_document(file.name)
    return f"已存入知识库， 共 {n} 块"

with gr.Blocks(title = "袁总的AI助手") as demo:
    gr.Markdown("# 袁总的AI助手")
    with gr.Row():
        file_box = gr.File(label = "上传文档（txt/pdf）", file_types = [".txt", ".pdf"])
        upload_btn = gr.Button("存入知识库")
    status = gr.Textbox(label = "状态", interactive = False)
    upload_btn.click(fn = upload, inputs = file_box, outputs = status)
    gr.ChatInterface(fn = chat)

password = os.environ["DEMO_PASSWORD"]
demo.launch(auth = ("yuan", password))