"""
Advanced RAG System with Web3-specific optimizations and Cloudinary support
"""
import os
import requests
from typing import List, Dict, Any
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import SentenceTransformerEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from src.core.llm_gateway import Web3LLMGateway
from src.config.settings import config
from src.utils.cloudinary_manager import get_cloudinary_manager

class Web3RAGSystem:
    """
    Advanced RAG system optimized for Web3 and DeFi content
    """
    
    def __init__(self):
        self.vectorstore = None
        self.llm = None
        self.rag_chain = None
        self._initialize_system()
    
    def _initialize_system(self):
        """Initialize the RAG system components"""
        print("🔄 Initializing Web3 RAG System...")
        
        # Initialize LLM Gateway (mandatory)
        if not config.llm.api_key or not config.llm.base_url:
            raise ValueError("LLM Gateway configuration is required. Please set LLM_GATEWAY_API_KEY and LLM_BASE_URL in .env file")
        
        self.llm = Web3LLMGateway()
        print("✅ Using LLM Gateway")
        
        # Load and process documents
        self._load_knowledge_base()
        
        # Create RAG chain
        self._create_rag_chain()
        
        print("✅ Web3 RAG System initialized successfully!")
    
    def _load_knowledge_base(self):
        """Load and process the knowledge base from Cloudinary or local file"""
        documents = []
        
        # Get current FAQ ID from FAQ manager if available
        current_faq_id = config.rag.cloudinary_file_id
        try:
            from src.api.faq_manager import faq_manager
            current_faq_id = faq_manager.current_faq_id
            print(f"📋 Using FAQ ID: {current_faq_id}")
        except ImportError:
            print(f"📋 Using configured FAQ ID: {current_faq_id}")
        
        # Try to load from Cloudinary first
        cloudinary_manager = get_cloudinary_manager()
        if cloudinary_manager and current_faq_id:
            try:
                print("🌐 Loading knowledge base from Cloudinary...")
                local_path = cloudinary_manager.download_file(
                    current_faq_id, 
                    "rag-bot", 
                    f"data/faqs_{current_faq_id}.txt"
                )
                loader = TextLoader(local_path)
                documents = loader.load()
                print(f"✅ Knowledge base loaded from Cloudinary (ID: {current_faq_id})")
            except Exception as e:
                print(f"⚠️ Failed to load from Cloudinary: {e}")
                print("🔄 Falling back to local file...")
        
        # Fallback to local file
        if not documents:
            if not os.path.exists(config.rag.knowledge_base_path):
                raise FileNotFoundError(f"Knowledge base not found: {config.rag.knowledge_base_path}")
            
            print("📁 Loading knowledge base from local file...")
            loader = TextLoader(config.rag.knowledge_base_path)
            documents = loader.load()
            print("✅ Knowledge base loaded from local file")
        
        # Split documents with Web3-optimized settings
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=config.rag.chunk_size,
            chunk_overlap=config.rag.chunk_overlap,
            separators=["\n\n", "\n", ". ", "! ", "? ", " ", ""]
        )
        
        split_docs = text_splitter.split_documents(documents)
        
        # Create embeddings
        embeddings = SentenceTransformerEmbeddings(
            model_name=config.rag.embedding_model
        )
        
        # Create vector store
        self.vectorstore = Chroma.from_documents(
            documents=split_docs,
            embedding=embeddings,
            persist_directory=config.rag.vector_db_path
        )
        
        print(f"📚 Loaded {len(split_docs)} document chunks")
    
    def _create_rag_chain(self):
        """Create the RAG chain with Web3-specific prompt"""
        
        # Web3-optimized prompt template
        template = """
        You are an expert AI assistant for the QuantumChain Protocol, a cutting-edge Web3 platform.

        Context about QuantumChain Protocol:
        {context}

        User Question: {question}

        Instructions:
        1. Provide accurate, helpful information about QuantumChain Protocol
        2. Use Web3 terminology appropriately (DeFi, smart contracts, tokens, etc.)
        3. If the question is about technical implementation, provide code examples when relevant
        4. If you don't know something specific, say so clearly
        5. Always maintain a professional, knowledgeable tone
        6. Consider the user's technical level and adjust explanations accordingly

        Response:
        """
        
        prompt = ChatPromptTemplate.from_template(template)
        
        # Create retriever with Web3-specific search parameters
        retriever = self.vectorstore.as_retriever(
            search_type="similarity",
            search_kwargs={"k": 3}
        )
        
        # Create RAG chain
        self.rag_chain = (
            {"context": retriever, "question": RunnablePassthrough()}
            | prompt
            | self.llm
            | StrOutputParser()
        )
    
    def query(self, question: str) -> str:
        """Query the RAG system"""
        try:
            response = self.rag_chain.invoke(question)
            return response
        except Exception as e:
            print(f"❌ RAG query failed: {e}")
            return "I apologize, but I'm experiencing technical difficulties. Please try again later."
    
    def get_relevant_context(self, question: str, k: int = 3) -> List[Document]:
        """Get relevant context documents for a question"""
        try:
            retriever = self.vectorstore.as_retriever(search_kwargs={"k": k})
            return retriever.get_relevant_documents(question)
        except Exception as e:
            print(f"❌ Context retrieval failed: {e}")
            return []
    
    def add_document(self, content: str, metadata: Dict[str, Any] = None):
        """Add a new document to the knowledge base"""
        try:
            doc = Document(page_content=content, metadata=metadata or {})
            self.vectorstore.add_documents([doc])
            print("✅ Document added to knowledge base")
        except Exception as e:
            print(f"❌ Failed to add document: {e}")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get RAG system statistics"""
        try:
            collection = self.vectorstore._collection
            return {
                "total_documents": collection.count(),
                "embedding_model": config.rag.embedding_model,
                "chunk_size": config.rag.chunk_size,
                "vector_db_path": config.rag.vector_db_path
            }
        except Exception as e:
            print(f"❌ Failed to get stats: {e}")
            return {}
