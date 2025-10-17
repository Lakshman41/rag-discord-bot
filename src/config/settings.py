"""
Configuration settings for the QuantumChain RAG Bot
"""
import os
from typing import Optional
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass
class Web3Config:
    """Web3 specific configuration"""
    rpc_url: str = os.getenv("WEB3_RPC_URL", "https://mainnet.infura.io/v3/your-key")
    chain_id: int = int(os.getenv("CHAIN_ID", "1"))
    contract_address: str = os.getenv("CONTRACT_ADDRESS", "")
    gas_limit: int = int(os.getenv("GAS_LIMIT", "300000"))
    max_fee_per_gas: int = int(os.getenv("MAX_FEE_PER_GAS", "20000000000"))
    
@dataclass
class DiscordConfig:
    """Discord bot configuration"""
    bot_token: str = os.getenv("DISCORD_BOT_TOKEN", "")
    target_channel_id: int = int(os.getenv("DISCORD_TARGET_CHANNEL_ID", "0"))
    escalation_channel_id: int = int(os.getenv("ESCALATION_CHANNEL_ID", "0"))
    
@dataclass
class LLMConfig:
    """LLM Gateway configuration"""
    api_key: str = os.getenv("LLM_GATEWAY_API_KEY", "")
    base_url: str = os.getenv("LLM_BASE_URL", "")
    timeout: int = int(os.getenv("LLM_TIMEOUT", "30"))
    max_retries: int = int(os.getenv("LLM_MAX_RETRIES", "3"))
    
@dataclass
class CloudinaryConfig:
    """Cloudinary configuration"""
    cloud_name: str = os.getenv("CLOUDINARY_CLOUD_NAME", "")
    api_key: str = os.getenv("CLOUDINARY_API_KEY", "")
    api_secret: str = os.getenv("CLOUDINARY_API_SECRET", "")

@dataclass
class RAGConfig:
    """RAG system configuration"""
    knowledge_base_path: str = os.getenv("KNOWLEDGE_BASE_PATH", "data/FAQs.txt")
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
    chunk_size: int = int(os.getenv("CHUNK_SIZE", "1000"))
    chunk_overlap: int = int(os.getenv("CHUNK_OVERLAP", "200"))
    vector_db_path: str = os.getenv("VECTOR_DB_PATH", "./data/vector_db")
    cloudinary_file_id: str = os.getenv("CLOUDINARY_FILE_ID", "faqs")
    use_cloudinary: bool = os.getenv("USE_CLOUDINARY", "false").lower() == "true"
    
@dataclass
class LangGraphConfig:
    """LangGraph workflow configuration"""
    max_retries: int = int(os.getenv("WORKFLOW_MAX_RETRIES", "3"))
    timeout: int = int(os.getenv("WORKFLOW_TIMEOUT", "60"))
    enable_checkpointing: bool = os.getenv("ENABLE_CHECKPOINTING", "true").lower() == "true"
    checkpoint_path: str = os.getenv("CHECKPOINT_PATH", "./data/checkpoints")

class Config:
    """Main configuration class"""
    def __init__(self):
        self.web3 = Web3Config()
        self.discord = DiscordConfig()
        self.llm = LLMConfig()
        self.cloudinary = CloudinaryConfig()
        self.rag = RAGConfig()
        self.langgraph = LangGraphConfig()
        
        # Validate required settings
        self._validate_config()
    
    def _validate_config(self):
        """Validate that all required configuration is present"""
        required_settings = [
            (self.discord.bot_token, "DISCORD_BOT_TOKEN"),
            (self.discord.target_channel_id, "DISCORD_TARGET_CHANNEL_ID"),
        ]
        
        missing = [name for value, name in required_settings if not value]
        if missing:
            print(f"⚠️ Missing Discord configuration: {', '.join(missing)}")
            print("   Bot will run in test mode without Discord integration")
        
        # LLM settings are required
        if not self.llm.api_key or not self.llm.base_url:
            print("❌ LLM Gateway configuration is required!")
            print("   Please set LLM_GATEWAY_API_KEY and LLM_BASE_URL in .env file")

# Global config instance
config = Config()
