import os
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain_community.document_loaders import TextLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter


load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

embeddings = OpenAIEmbeddings(
    model = "text-embedding-v4",
    base_url = os.getenv("DASHSCOPE_BASE_URL"),
    api_key = os.getenv("DASHSCOPE_API_KEY"),
    check_embedding_ctx_length = False,
)

vector_store = Chroma(
    collection_name = "yuan_kb",
    embedding_function = embeddings,
    persist_directory = "./chroma_kb",
)



def add_document(file_path):
    if file_path.endswith(".pdf"):
        docs = PyPDFLoader(file_path).load()
    else:
        docs = TextLoader(file_path, encoding = "utf-8").load()
    splitter = RecursiveCharacterTextSplitter(chunk_size = 500, chunk_overlap = 50)
    chunks = splitter.split_documents(docs)
    vector_store.add_documents(chunks)
    return len(chunks)



from langchain_core.tools import create_retriever_tool
kb_tool = create_retriever_tool(
    vector_store.as_retriever(search_kwargs = {"k" : 3}),
    name = "search_knowledge_base",
    description = "当问题涉及用户上传的文档内容时，用这个工具查知识库。查天气、新闻等实时信息不要用它。",
    
)
