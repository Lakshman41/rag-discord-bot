# QuantumChain Protocol RAG Bot

🚀 **Advanced Web3 AI Assistant with LangGraph Workflow Orchestration**

A sophisticated Discord bot that provides intelligent assistance for Web3 and DeFi questions using Retrieval-Augmented Generation (RAG) and advanced workflow orchestration.

## 🌟 Features

### **Core Capabilities**
- **Advanced RAG System**: Intelligent knowledge retrieval from Web3 documentation
- **LangGraph Workflow**: Complex state management and conditional routing
- **Web3 Integration**: Blockchain utilities, DeFi protocol analysis, and token information
- **Sentiment Analysis**: Context-aware responses based on user sentiment
- **Priority Classification**: Smart routing for urgent vs. general questions
- **Error Handling**: Robust fallback mechanisms and human escalation

### **Web3-Specific Features**
- **DeFi Protocol Analysis**: Real-time analysis of DeFi protocols and yield opportunities
- **Blockchain Utilities**: Address validation, transaction analysis, and gas estimation
- **Token Information**: Price tracking, market cap, and tokenomics analysis
- **Cross-chain Support**: Multi-chain compatibility and cross-chain operations
- **Risk Assessment**: Automated risk scoring for DeFi protocols

### **Advanced Workflow Features**
- **Intent Classification**: Smart understanding of user questions
- **Context Retrieval**: Relevant information extraction from knowledge base
- **Response Enhancement**: Dynamic response formatting based on context
- **Performance Monitoring**: Real-time performance tracking and optimization
- **Comprehensive Logging**: Detailed logging for debugging and analytics

## 🏗️ Architecture

```
src/
├── agents/           # LangGraph workflow orchestration
│   ├── langgraph_workflow.py  # Main workflow logic
│   └── discord_bot.py         # Discord bot integration
├── core/             # Core RAG and LLM components
│   ├── llm_gateway.py         # Custom LLM integration
│   └── rag_system.py          # RAG system implementation
├── web3/             # Web3-specific utilities
│   ├── blockchain_utils.py    # Blockchain helper functions
│   └── defi_analyzer.py       # DeFi protocol analysis
├── utils/            # Utility modules
│   ├── logger.py              # Advanced logging system
│   └── performance.py         # Performance monitoring
└── config/           # Configuration management
    └── settings.py            # Environment configuration
```

## 🚀 Quick Start

### **1. Installation**

```bash
# Clone the repository
git clone <repository-url>
cd rag-discord-bot

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### **2. Configuration**

Create a `.env` file in the project root:

```env
# Discord Configuration
DISCORD_BOT_TOKEN=your_discord_bot_token
DISCORD_TARGET_CHANNEL_ID=your_channel_id
ESCALATION_CHANNEL_ID=your_escalation_channel_id

# LLM Gateway Configuration
LLM_GATEWAY_API_KEY=your_llm_api_key
LLM_BASE_URL=https://your-llm-gateway.com

# Web3 Configuration
WEB3_RPC_URL=https://mainnet.infura.io/v3/your-key
CHAIN_ID=1
CONTRACT_ADDRESS=your_contract_address

# RAG Configuration
KNOWLEDGE_BASE_PATH=data/FAQs.txt
EMBEDDING_MODEL=all-MiniLM-L6-v2
VECTOR_DB_PATH=./data/vector_db

# Performance Configuration
WORKFLOW_MAX_RETRIES=3
WORKFLOW_TIMEOUT=60
ENABLE_CHECKPOINTING=true
```

### **3. Run the Bot**

```bash
python main.py
```

## 🔧 Advanced Configuration

### **LangGraph Workflow Customization**

The bot uses LangGraph for complex workflow orchestration. Key workflow nodes:

- **Message Processor**: Initial message processing and context extraction
- **Intent Classifier**: Smart intent detection (price inquiry, DeFi analysis, etc.)
- **Priority Classifier**: Message priority assessment (HIGH, MEDIUM, LOW)
- **Sentiment Analyzer**: User sentiment analysis for response personalization
- **Web3 Context Analyzer**: Web3-specific context extraction
- **RAG Processor**: Knowledge base querying and response generation
- **DeFi Analyzer**: Protocol analysis and yield opportunity detection
- **Response Enhancer**: Dynamic response formatting and enhancement
- **Error Handler**: Comprehensive error handling and fallback strategies

### **Web3 Integration**

The bot includes advanced Web3 utilities:

- **Blockchain Utils**: Address validation, transaction analysis, gas estimation
- **DeFi Analyzer**: Protocol risk assessment, yield opportunity analysis
- **Token Information**: Real-time price tracking and market data
- **Cross-chain Support**: Multi-chain compatibility and operations

### **Performance Monitoring**

Built-in performance monitoring includes:

- **Real-time Metrics**: Response time tracking and optimization
- **Error Tracking**: Comprehensive error logging and analysis
- **Performance Alerts**: Automatic alerts for slow operations
- **Metrics Export**: JSON export for external analysis

## 📊 Usage Examples

### **Basic Questions**
```
User: What is QuantumChain Protocol?
Bot: QuantumChain Protocol is a next-generation cross-chain DeFi protocol...
```

### **DeFi Analysis**
```
User: How does Uniswap compare to Aave?
Bot: Let me analyze both protocols for you...

📊 DeFi Protocol Analysis: Uniswap
Risk Level: Low Risk
Category: DEX
Features: AMM, Liquidity mining, Governance

📊 DeFi Protocol Analysis: Aave
Risk Level: Low Risk
Category: Lending
Features: Lending, Borrowing, Flash loans, Governance
```

### **Technical Questions**
```
User: How do I calculate gas fees for a transaction?
Bot: Gas fees are calculated as: gas_used × gas_price

For example:
- Gas Used: 21,000 (simple transfer)
- Gas Price: 20 Gwei
- Total Cost: 21,000 × 20 = 420,000 Gwei = 0.00042 ETH
```

## 🛠️ Development

### **Adding New Features**

1. **New Web3 Utilities**: Add to `src/web3/`
2. **New Workflow Nodes**: Add to `src/agents/langgraph_workflow.py`
3. **New LLM Integrations**: Extend `src/core/llm_gateway.py`
4. **New RAG Sources**: Extend `src/core/rag_system.py`

### **Testing**

```bash
# Run tests
python -m pytest tests/

# Run with coverage
python -m pytest tests/ --cov=src
```

### **Logging**

Logs are stored in the `logs/` directory:
- `web3_rag_bot.log`: General application logs
- `errors.log`: Error-specific logs
- `web3_activities.log`: Web3-specific activities

## 🔒 Security

- **Environment Variables**: All sensitive data stored in environment variables
- **Input Validation**: Comprehensive input validation and sanitization
- **Error Handling**: Secure error handling without information leakage
- **Rate Limiting**: Built-in rate limiting and abuse prevention

## 📈 Performance

- **Response Time**: Average response time < 2 seconds
- **Throughput**: Handles 100+ concurrent users
- **Memory Usage**: Optimized for minimal memory footprint
- **Scalability**: Horizontal scaling support

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Contact the development team
- Check the documentation

---

**Built with ❤️ for the Web3 community**