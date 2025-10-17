#!/usr/bin/env python3
"""
RAG Server for n8n Integration
This server provides a REST API that n8n can call to get RAG responses
"""

import os
import json
from flask import Flask, request, jsonify
from dotenv import load_dotenv

# Import our existing RAG functionality
from rag_core_clean import load_and_split_documents, create_in_memory_vector_store, setup_rag_chain

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Global variables for RAG system
rag_chain = None
knowledge_base_content = None

def initialize_rag_system():
    """Initialize the RAG system with our knowledge base"""
    global rag_chain, knowledge_base_content
    
    print("🔄 Initializing RAG system...")
    
    # Load knowledge base from FAQs.txt
    with open('FAQs.txt', 'r', encoding='utf-8') as f:
        knowledge_base_content = f.read()
    
    # Process knowledge base and create vector store
    documents = load_and_split_documents(knowledge_base_content)
    vectorstore = create_in_memory_vector_store(documents)
    
    # Setup RAG chain
    llm_gateway_url = "http://0.0.0.0:8000/api/v1/execute"
    llm_gateway_api_key = os.getenv("LLM_GATEWAY_API_KEY")
    
    rag_chain = setup_rag_chain(vectorstore, llm_gateway_url, llm_gateway_api_key)
    
    print("✅ RAG system initialized successfully!")

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "message": "RAG server is running"})

@app.route('/rag', methods=['POST'])
def get_rag_response():
    """Main RAG endpoint that n8n will call"""
    try:
        # Get the question from the request
        data = request.get_json()
        question = data.get('question', '')
        channel_id = data.get('channel_id', '')
        
        if not question:
            return jsonify({"error": "No question provided"}), 400
        
        print(f"🤖 Processing question: {question}")
        
        # Get RAG response
        response = rag_chain.invoke(question)
        
        print(f"✅ Generated response: {response[:100]}...")
        
        # Return response in the format n8n expects
        return jsonify({
            "response": response,
            "channel_id": channel_id,
            "status": "success"
        })
        
    except Exception as e:
        print(f"❌ Error processing question: {e}")
        return jsonify({
            "error": f"Error processing question: {str(e)}",
            "status": "error"
        }), 500

@app.route('/test', methods=['GET'])
def test_rag():
    """Test endpoint to verify RAG system works"""
    try:
        test_question = "What is QuantumChain Protocol?"
        response = rag_chain.invoke(test_question)
        return jsonify({
            "question": test_question,
            "response": response,
            "status": "success"
        })
    except Exception as e:
        return jsonify({
            "error": f"Test failed: {str(e)}",
            "status": "error"
        }), 500

if __name__ == '__main__':
    print("🚀 Starting RAG Server...")
    
    # Initialize RAG system
    initialize_rag_system()
    
    # Start the server
    print("🌐 RAG Server running on http://localhost:5001")
    print("📋 Available endpoints:")
    print("   GET  /health - Health check")
    print("   POST /rag    - Get RAG response")
    print("   GET  /test   - Test RAG system")
    print("\n🔄 Ready to receive requests from n8n!")
    
    app.run(host='0.0.0.0', port=5001, debug=True)
