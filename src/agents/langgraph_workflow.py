"""
Advanced LangGraph workflow for Web3 RAG Bot
"""
import asyncio
from typing import Dict, List, Optional, TypedDict, Annotated, Any
from datetime import datetime
from dataclasses import dataclass

from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import ToolNode

from src.core.rag_system import Web3RAGSystem
from src.web3.defi_analyzer import DeFiAnalyzer
from src.web3.blockchain_utils import Web3BlockchainUtils
from src.config.settings import config

# State definition for LangGraph
class Web3BotState(TypedDict):
    """State for the Web3 RAG Bot workflow"""
    messages: Annotated[List[BaseMessage], "The conversation history"]
    user_message: str
    user_id: str
    channel_id: str
    priority: str
    sentiment: str
    intent: str
    context: str
    response: str
    error: Optional[str]
    retry_count: int
    workflow_status: str
    web3_context: Dict[str, Any]
    metadata: Dict[str, Any]

@dataclass
class MessageContext:
    """Message context information"""
    user_id: str
    channel_id: str
    message_content: str
    timestamp: datetime
    user_role: str = "user"
    is_urgent: bool = False

class Web3LangGraphWorkflow:
    """
    Advanced LangGraph workflow for Web3 RAG Bot
    """
    
    def __init__(self):
        self.rag_system = Web3RAGSystem()
        self.defi_analyzer = DeFiAnalyzer()
        self.blockchain_utils = Web3BlockchainUtils(
            config.web3.rpc_url, 
            config.web3.chain_id
        )
        self.workflow = None
        self._setup_workflow()
    
    def _setup_workflow(self):
        """Setup the LangGraph workflow"""
        print("🔄 Setting up LangGraph workflow...")
        
        # Create the state graph
        workflow = StateGraph(Web3BotState)
        
        # Add nodes
        workflow.add_node("message_processor", self.message_processor)
        workflow.add_node("intent_classifier", self.intent_classifier)
        workflow.add_node("priority_classifier", self.priority_classifier)
        workflow.add_node("sentiment_analyzer", self.sentiment_analyzer)
        workflow.add_node("web3_context_analyzer", self.web3_context_analyzer)
        workflow.add_node("context_retriever", self.context_retriever)
        workflow.add_node("rag_processor", self.rag_processor)
        # workflow.add_node("defi_analyzer", self.defi_analyzer_node)  # Removed - causing response duplication
        workflow.add_node("response_enhancer", self.response_enhancer)
        workflow.add_node("response_validator", self.response_validator)
        workflow.add_node("error_handler", self.error_handler)
        workflow.add_node("fallback_generator", self.fallback_generator)
        workflow.add_node("escalation_handler", self.escalation_handler)
        
        # Add edges
        workflow.set_entry_point("message_processor")
        workflow.add_edge("message_processor", "intent_classifier")
        workflow.add_edge("intent_classifier", "priority_classifier")
        workflow.add_edge("priority_classifier", "sentiment_analyzer")
        workflow.add_edge("sentiment_analyzer", "web3_context_analyzer")
        workflow.add_edge("web3_context_analyzer", "context_retriever")
        workflow.add_edge("context_retriever", "rag_processor")
        
        # Simplified workflow - go directly to response enhancer
        workflow.add_edge("rag_processor", "response_enhancer")
        workflow.add_edge("response_enhancer", "response_validator")
        
        workflow.add_conditional_edges(
            "response_validator",
            self.should_handle_error,
            {
                "error": "error_handler",
                "success": END
            }
        )
        
        workflow.add_conditional_edges(
            "error_handler",
            self.should_escalate,
            {
                "escalate": "escalation_handler",
                "fallback": "fallback_generator"
            }
        )
        
        workflow.add_edge("fallback_generator", END)
        workflow.add_edge("escalation_handler", END)
        
        # Compile the workflow
        self.workflow = workflow.compile(checkpointer=MemorySaver())
        print("✅ LangGraph workflow ready!")
    
    async def message_processor(self, state: Web3BotState) -> Web3BotState:
        """Process incoming message and extract context"""
        print(f"📨 Processing message: {state['user_message']}")
        
        # Extract message context
        context = MessageContext(
            user_id=state['user_id'],
            channel_id=state['channel_id'],
            message_content=state['user_message'],
            timestamp=datetime.now()
        )
        
        # Update state
        state['metadata'] = {
            'context': context.__dict__,
            'processed_at': datetime.now().isoformat(),
            'workflow_version': '1.0.0'
        }
        
        return state
    
    async def intent_classifier(self, state: Web3BotState) -> Web3BotState:
        """Classify user intent"""
        message = state['user_message'].lower()
        
        # Intent classification logic
        if any(word in message for word in ['price', 'value', 'cost', 'worth']):
            intent = "price_inquiry"
        elif any(word in message for word in ['protocol', 'defi', 'yield', 'farming']):
            intent = "defi_analysis"
        elif any(word in message for word in ['transaction', 'tx', 'gas', 'fee']):
            intent = "transaction_help"
        elif any(word in message for word in ['how', 'what', 'why', 'explain']):
            intent = "explanation"
        elif any(word in message for word in ['compare', 'vs', 'difference']):
            intent = "comparison"
        else:
            intent = "general_question"
        
        state['intent'] = intent
        print(f"🎯 Intent classified as: {intent}")
        
        return state
    
    async def priority_classifier(self, state: Web3BotState) -> Web3BotState:
        """Classify message priority"""
        message = state['user_message'].lower()
        intent = state['intent']
        
        # Priority classification logic
        if any(word in message for word in ['urgent', 'help', 'error', 'bug', 'issue', 'problem']):
            priority = "HIGH"
        elif intent in ['transaction_help', 'price_inquiry']:
            priority = "MEDIUM"
        elif intent in ['defi_analysis', 'comparison']:
            priority = "MEDIUM"
        else:
            priority = "LOW"
        
        state['priority'] = priority
        print(f"🎯 Priority classified as: {priority}")
        
        return state
    
    async def sentiment_analyzer(self, state: Web3BotState) -> Web3BotState:
        """Analyze message sentiment"""
        message = state['user_message'].lower()
        
        # Sentiment analysis logic
        if any(word in message for word in ['frustrated', 'angry', 'annoyed', 'upset', 'terrible', 'awful']):
            sentiment = "negative"
        elif any(word in message for word in ['excited', 'amazing', 'awesome', 'great', 'love', 'fantastic']):
            sentiment = "positive"
        elif any(word in message for word in ['confused', 'don\'t understand', 'unclear', 'lost']):
            sentiment = "confused"
        else:
            sentiment = "neutral"
        
        state['sentiment'] = sentiment
        print(f"😊 Sentiment analyzed as: {sentiment}")
        
        return state
    
    async def web3_context_analyzer(self, state: Web3BotState) -> Web3BotState:
        """Analyze Web3-specific context"""
        message = state['user_message']
        
        # Extract Web3 context
        web3_context = {
            "contains_address": self.blockchain_utils.validate_address(
                self._extract_address(message)
            ),
            "contains_token": self._contains_token_reference(message),
            "contains_protocol": self._contains_protocol_reference(message),
            "chain_info": self.blockchain_utils.get_chain_info(),
            "intent": state['intent'],
            "sentiment": state['sentiment']
        }
        
        state['web3_context'] = web3_context
        print(f"🔗 Web3 context: {web3_context}")
        
        return state
    
    async def context_retriever(self, state: Web3BotState) -> Web3BotState:
        """Retrieve relevant context from knowledge base"""
        try:
            # Get relevant documents
            docs = self.rag_system.get_relevant_context(state['user_message'])
            
            # Combine context
            context = "\n\n".join([doc.page_content for doc in docs])
            state['context'] = context
            
            print(f"📚 Retrieved context: {len(context)} characters")
            
        except Exception as e:
            print(f"❌ Error retrieving context: {e}")
            state['context'] = "No relevant context found."
            state['error'] = str(e)
        
        return state
    
    async def rag_processor(self, state: Web3BotState) -> Web3BotState:
        """Process the RAG request"""
        try:
            # Query the RAG system
            response = self.rag_system.query(state['user_message'])
            state['response'] = response
            state['workflow_status'] = "success"
            
            print(f"✅ RAG processing successful - Response length: {len(response)}")
            print(f"📝 RAG Response: {response[:100]}...")
            
        except Exception as e:
            print(f"❌ RAG processing failed: {e}")
            state['error'] = str(e)
            state['workflow_status'] = "error"
        
        return state
    
    # DeFi analyzer removed - was causing response duplication
    
    async def response_enhancer(self, state: Web3BotState) -> Web3BotState:
        """Enhance the response based on context"""
        if state['workflow_status'] != "success":
            return state
        
        response = state['response']
        
        # Remove any raw document data
        if '[Document(metadata=' in response:
            response = response.split('[Document(metadata=')[0].strip()
        
        # Remove any "Based on the available information" prefix
        if response.startswith("Based on the available information"):
            # Only remove the prefix, don't split the response
            if response.endswith("appears to be a blockchain technology."):
                response = response.replace("Based on the available information, QuantumChain Protocol appears to be a blockchain technology.", "").strip()
            else:
                # Remove just the prefix, keep the rest of the response
                response = response.replace("Based on the available information, ", "").strip()
        
        # Keep response concise but don't truncate mid-sentence
        # Remove the character limit to allow complete responses
        
        # Ensure response is a single paragraph
        response = response.replace('\n\n', ' ').replace('\n', ' ').strip()
        
        state['response'] = response
        print(f"✨ Response enhanced - Final length: {len(response)}")
        print(f"📝 Final Response: {response}")
        
        return state
    
    async def response_validator(self, state: Web3BotState) -> Web3BotState:
        """Validate the response quality"""
        if state['workflow_status'] != "success":
            return state
        
        response = state['response']
        priority = state['priority']
        
        # Validation logic
        if len(response) < 10:
            state['error'] = "Response too short"
            state['workflow_status'] = "error"
        elif "don't know" in response.lower() and priority == "HIGH":
            state['error'] = "High priority question not answered"
            state['workflow_status'] = "error"
        elif not response.strip():
            state['error'] = "Empty response"
            state['workflow_status'] = "error"
        
        print(f"✅ Response validated: {state['workflow_status']}")
        
        return state
    
    async def error_handler(self, state: Web3BotState) -> Web3BotState:
        """Handle errors and determine next action"""
        error = state.get('error', 'Unknown error')
        priority = state['priority']
        retry_count = state.get('retry_count', 0)
        
        print(f"🔧 Handling error: {error}")
        
        # Determine next action
        if priority == "HIGH" and retry_count < config.langgraph.max_retries:
            state['retry_count'] = retry_count + 1
            state['workflow_status'] = "retry"
        elif priority == "HIGH":
            state['workflow_status'] = "escalate"
        else:
            state['workflow_status'] = "fallback"
        
        return state
    
    async def fallback_generator(self, state: Web3BotState) -> Web3BotState:
        """Generate fallback response"""
        state['response'] = (
            "I'm experiencing some technical difficulties with my Web3 knowledge base. "
            "I've escalated your question to our support team who will respond shortly. "
            "Thank you for your patience!"
        )
        state['workflow_status'] = "fallback"
        print("🔄 Fallback response generated")
        
        return state
    
    async def escalation_handler(self, state: Web3BotState) -> Web3BotState:
        """Handle escalation for high-priority issues"""
        state['response'] = (
            "🚨 **URGENT: Your message has been escalated to our Web3 support team for immediate attention.**\n\n"
            "I'm experiencing technical difficulties, but our team will respond shortly. "
            "Thank you for your patience!"
        )
        state['workflow_status'] = "escalated"
        print("🚨 Message escalated to human support")
        
        return state
    
    def should_analyze_defi(self, state: Web3BotState) -> str:
        """Determine if DeFi analysis is needed"""
        intent = state.get('intent', '')
        message = state.get('user_message', '').lower()
        
        if intent in ['defi_analysis', 'comparison'] or any(
            protocol in message for protocol in ['quantumchain', 'uniswap', 'aave', 'compound']
        ):
            return "defi_analysis"
        return "enhance_response"
    
    def should_handle_error(self, state: Web3BotState) -> str:
        """Determine if we should handle an error"""
        return "error" if state.get('error') else "success"
    
    def should_escalate(self, state: Web3BotState) -> str:
        """Determine if we should escalate"""
        if state['workflow_status'] == "escalate":
            return "escalate"
        else:
            return "fallback"
    
    def _extract_address(self, message: str) -> str:
        """Extract Ethereum address from message"""
        import re
        pattern = r'0x[a-fA-F0-9]{40}'
        match = re.search(pattern, message)
        return match.group(0) if match else ""
    
    def _contains_token_reference(self, message: str) -> bool:
        """Check if message contains token references"""
        tokens = ['eth', 'btc', 'usdc', 'usdt', 'dai', 'qcp', 'qct']
        return any(token in message.lower() for token in tokens)
    
    def _contains_protocol_reference(self, message: str) -> bool:
        """Check if message contains protocol references"""
        protocols = ['quantumchain', 'uniswap', 'aave', 'compound', 'curve', 'yearn']
        return any(protocol in message.lower() for protocol in protocols)
    
    def _extract_protocol_name(self, message: str) -> Optional[str]:
        """Extract protocol name from message"""
        protocols = ['quantumchain', 'uniswap', 'aave', 'compound', 'curve', 'yearn']
        message_lower = message.lower()
        
        for protocol in protocols:
            if protocol in message_lower:
                return protocol
        return None
    
    def _format_defi_analysis(self, analysis: Dict[str, Any]) -> str:
        """Format DeFi analysis for response"""
        if "error" in analysis:
            return f"⚠️ *DeFi Analysis Error: {analysis['error']}*"
        
        protocol_info = analysis.get('protocol_info', {})
        risk_analysis = analysis.get('risk_analysis', {})
        
        return f"""
        📊 **DeFi Protocol Analysis: {protocol_info.get('name', 'Unknown')}**
        
        **Risk Level:** {risk_analysis.get('risk_level', 'Unknown')}
        **Category:** {protocol_info.get('category', 'Unknown')}
        **Features:** {', '.join(protocol_info.get('features', [])[:3])}
        
        *For detailed analysis, visit our DeFi dashboard.*
        """
    
    async def process_message(self, message: str, user_id: str, channel_id: str) -> str:
        """Process a message through the LangGraph workflow"""
        print(f"🚀 PROCESS_MESSAGE CALLED for: {message}")
        
        # Create initial state
        initial_state = Web3BotState(
            messages=[],
            user_message=message,
            user_id=user_id,
            channel_id=channel_id,
            priority="LOW",
            sentiment="neutral",
            intent="general_question",
            context="",
            response="",
            error=None,
            retry_count=0,
            workflow_status="processing",
            web3_context={},
            metadata={}
        )
        
        # Create configuration for checkpointer
        config = {"configurable": {"thread_id": f"{user_id}_{channel_id}"}}
        
        # Run the workflow
        result = await self.workflow.ainvoke(initial_state, config=config)
        
        print(f"🏁 WORKFLOW COMPLETED - Response: {result['response']}")
        return result['response']
