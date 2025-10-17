import os
from dotenv import load_dotenv
import requests

from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import SentenceTransformerEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain_core.documents import Document
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_core.outputs import ChatGeneration, ChatResult

# Load environment variables
load_dotenv()
LLM_GATEWAY_API_KEY = os.getenv("LLM_GATEWAY_API_KEY")

# --- Configuration ---
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"
LLM_GATEWAY_URL = "http://0.0.0.0:8000/api/v1/execute"

# --- Custom LLM Gateway Integration ---
class CustomLLMGateway(BaseChatModel):
    """Custom LLM class to integrate with the external LLM Gateway service."""

    url: str
    api_key: str

    def _generate(self, messages: list[BaseMessage], stop=None) -> ChatResult:
        prompt_text = messages[-1].content if messages else ""

        headers = {
            "X-API-Key": self.api_key,
            "Content-Type": "application/json"
        }
        payload = {"prompt": prompt_text}
        
        try:
            response = requests.post(self.url, headers=headers, json=payload, timeout=60)
            response.raise_for_status()
            data = response.json()
            if "text_content" in data:
                # Create a proper ChatResult object
                generation = ChatGeneration(message=AIMessage(content=data["text_content"]))
                return ChatResult(generations=[generation])
            else:
                raise ValueError(f"LLM Gateway response missing 'text_content': {data}")
        except requests.exceptions.RequestException as e:
            raise ConnectionError(f"Failed to connect to LLM Gateway at {self.url}: {e}")
        except Exception as e:
            raise RuntimeError(f"An unexpected error occurred with LLM Gateway: {e}")

    @property
    def _llm_type(self) -> str:
        return "custom_llm_gateway"

# --- Helper Functions ---
def load_and_split_documents(content_string):
    documents = [Document(page_content=content_string)]
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    return text_splitter.split_documents(documents)

def create_in_memory_vector_store(documents):
    embeddings = SentenceTransformerEmbeddings(model_name=EMBEDDING_MODEL_NAME)
    vectorstore = Chroma.from_documents(documents, embeddings)
    return vectorstore

def setup_rag_chain(vectorstore, llm_gateway_url, llm_gateway_api_key):
    if not llm_gateway_api_key:
        raise ValueError("LLM_GATEWAY_API_KEY is not set. Please set it as an environment variable.")
        
    llm = CustomLLMGateway(url=llm_gateway_url, api_key=llm_gateway_api_key)
    retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

    template = """You are an AI assistant for the QuantumChain Protocol. Use the following context to answer the question. If you don't know the answer, just say that you don't have enough information, don't try to make up an answer.

    Context: {context}

    Question: {question}

    Answer:"""
    prompt = ChatPromptTemplate.from_template(template)

    rag_chain = (
        {"context": retriever, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )
    return rag_chain
