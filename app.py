import os
import uuid
import gradio as gr
from dotenv import load_dotenv
from agent_core import agent
from RAG import add_document
from datetime import datetime, timedelta
from db import init_db, save_message, get_history, save_document, get_documents


load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))
password = os.environ["DEMO_PASSWORD"]

init_db()
loaded_threads = set()


def unlock(pwd):
    if pwd == password:
        return True, "已解锁，可以聊天和上传文档。"
    return False, "密码不对"


def chat(message, history, unlocked, visitor_id, request: gr.Request):
    if not unlocked:
        return "请先在上方输入访问密码解锁。", visitor_id
    thread_id = visitor_id or uuid.uuid4().hex
    

    history_messages = []
    if thread_id not in loaded_threads:
        for role, content in get_history(thread_id):
            history_messages.append({"role": role, "content": content})
        loaded_threads.add(thread_id)
        

    save_message(thread_id, "user", message)

    result = agent.invoke(
        {"messages": history_messages + [{"role": "user", "content" : message}]},
        config = {"configurable": {"thread_id": thread_id}},
    )
    answer = result["messages"][-1].content
    save_message(thread_id, "assistant", answer)
    return answer, thread_id



MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB
MAX_DOCUMENTS = 20
def upload(file, unlocked, visitor_id):
    if not unlocked:
        return "请先解锁再上传。"
    if file is None:
        return "先选择一个 txt 或 pdf 文件。"
    
    size = os.path.getsize(file.name)
    if size > MAX_FILE_SIZE:
        return f"文件太大了 ({size / 1024 / 1024:.2f}MB), 上限 5MB 请换小一点的文件。"
    if len(get_documents(visitor_id or "unknown")) >= MAX_DOCUMENTS:
        return "您已上传 20 份文档， 达到上限，请联系管理员。"

    count = add_document(file.name)
    save_document(visitor_id or "unknown", os.path.basename(file.name), count)
    return f"已存入知识库，共 {count} 块。"


def list_documents(unlocked, visitor_id):
    if not unlocked:
        return "请先解锁再查看。"
    if not visitor_id:
        return "您还没有记录，先上传一份文档。"
    rows = get_documents(visitor_id)
    if not rows:
        return "你还没有上传过文档。"
    lines = []
    for file_name, chunk_count,created_at in rows:
        moment = datetime.strptime(created_at, "%Y-%m-%d %H:%M:%S") + timedelta(hours=8)
        lines.append(f"{file_name} | {chunk_count}块 | {moment:%Y-%m-%d %H:%M}")
    return "\n".join(lines)




with gr.Blocks(title = "袁总的AI助手") as demo:
    unlocked = gr.State(False)
    visitor_id = gr.BrowserState("", storage_key = "yuan-agent-visitor-id", secret = password)
    with gr.Row():
        pwd_box = gr.Textbox(label = "访问密码", type = "password")
        unlock_btn = gr.Button("解锁")
    status = gr.Textbox(label = "状态", interactive = False)
    unlock_btn.click(fn = unlock, inputs = pwd_box, outputs = [unlocked, status])
    with gr.Row():
        file_box = gr.File(label = "上传文档", file_types = [".txt", ".pdf"])
        upload_btn = gr.Button("存入知识库")
    upload_btn.click(fn = upload, inputs = [file_box, unlocked, visitor_id], outputs = status)
    with gr.Row():
        list_btn = gr.Button("查看我传过的文档")
    doc_list = gr.Textbox(label = "我传过的文档", lines = 5, interactive = False)
    list_btn.click(fn = list_documents, inputs = [unlocked, visitor_id], outputs = doc_list)
    gr.ChatInterface(fn = chat, additional_inputs = [unlocked, visitor_id], additional_outputs = [visitor_id])

demo.launch()