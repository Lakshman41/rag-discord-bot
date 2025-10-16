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
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_core.outputs import ChatGeneration, ChatResult

# Load environment variables
load_dotenv()
LLM_GATEWAY_API_KEY = os.getenv("LLM_GATEWAY_API_KEY")

# --- Configuration ---
KNOWLEDGE_BASE_PATH = "FAQs.txt"
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2" # A good, lightweight embedding model from Hugging Face
CHROMA_DB_DIRECTORY = "./chroma_db" # Directory to store the ChromaDB vector store
# Get base URL from environment
LLM_BASE_URL = os.getenv("LLM_BASE_URL")

# Define endpoint separately
ENDPOINT = "/api/v1/execute"

# Combine base URL and endpoint
LLM_GATEWAY_URL = f"{LLM_BASE_URL}{ENDPOINT}"

# --- Custom LLM Gateway Integration ---
class CustomLLMGateway(BaseChatModel ):
    """Custom LLM class to integrate with the external LLM Gateway service."""

    url: str
    api_key: str

    def _generate(self, messages: list[BaseMessage], stop=None) -> ChatResult:
        # Convert LangChain messages to a simple prompt string for the gateway
        # For a RAG chain, the last message is typically the user's question with context
        prompt_text = messages[-1].content if messages else ""

        headers = {
            "X-API-Key": self.api_key,
            "Content-Type": "application/json"
        }
        payload = {"prompt": prompt_text}
        
        try:
            response = requests.post(self.url, headers=headers, json=payload, timeout=60)
            response.raise_for_status() # Raise an exception for HTTP errors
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

# --- 1. Load and Process Knowledge Base ---
def load_and_split_documents(file_path):
    print(f"Loading documents from {file_path}...")
    loader = TextLoader(file_path)
    documents = loader.load()
    # Split documents into smaller chunks for better retrieval
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    split_docs = text_splitter.split_documents(documents)
    print(f"Split into {len(split_docs)} chunks.")
    return split_docs

# --- 2. Create or Load Vector Store ---
def get_vector_store(documents, db_directory):
    embeddings = SentenceTransformerEmbeddings(model_name=EMBEDDING_MODEL_NAME)
    
    # Check if vector store already exists
    if os.path.exists(db_directory) and os.listdir(db_directory):
        print(f"Loading existing vector store from {db_directory}...")
        vectorstore = Chroma(persist_directory=db_directory, embedding_function=embeddings)
    else:
        print(f"Creating new vector store and persisting to {db_directory}...")
        vectorstore = Chroma.from_documents(documents, embeddings, persist_directory=db_directory)
        vectorstore.persist() # Ensure it's written to disk
    print("Vector store ready.")
    return vectorstore

# --- 3. Define RAG Chain ---
def setup_rag_chain(vectorstore, llm_gateway_url, llm_gateway_api_key):
    if not llm_gateway_api_key:
        raise ValueError("LLM_GATEWAY_API_KEY is not set. Please set it in your .env file.")
    
    # Initialize our custom LLM gateway class
    llm = CustomLLMGateway(url=llm_gateway_url, api_key=llm_gateway_api_key)

    # Retrieve top 3 most relevant document chunks
    retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

    # Define the prompt template for the LLM
    template = """You are an AI assistant for the QuantumChain Protocol. Use the following context to answer the question. If you don't know the answer, just say that you don't have enough information, don't try to make up an answer.

    Context: {context}

    Question: {question}

    Answer:"""
    prompt = ChatPromptTemplate.from_template(template)

    # Construct the RAG chain using LangChain Expression Language (LCEL)
    rag_chain = (
        {"context": retriever, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )
    return rag_chain

# --- Main Execution for Local Testing ---
if __name__ == "__main__":
    if not LLM_GATEWAY_API_KEY:
        print("Error: LLM_GATEWAY_API_KEY environment variable not set.")
        print("Please create a .env file in the same directory as this script and add: LLM_GATEWAY_API_KEY='YOUR_GENERATED_KEY_HERE'")
        exit()

    print("\n--- Starting Local RAG Demo with LLM Gateway ---")
    
    # Load and split documents
    documents = load_and_split_documents(KNOWLEDGE_BASE_PATH)

    # Create or load vector store
    vectorstore = get_vector_store(documents, CHROMA_DB_DIRECTORY)

    # Setup RAG chain
    rag_chain = setup_rag_chain(vectorstore, LLM_GATEWAY_URL, LLM_GATEWAY_API_KEY)
    print("RAG chain ready for queries.")

    while True:
        query = input("\nAsk a question about QuantumChain Protocol (or type 'exit' to quit): ")
        if query.lower() == 'exit':
            break
        if not query.strip():
            continue

        print("Thinking...")
        try:
            response = rag_chain.invoke(query)
            print(f"\nBot: {response}")
        except Exception as e:
            print(f"An error occurred: {e}")

    print("Exiting RAG demo.")


