"""
Custom LLM Gateway integration for Web3 RAG Bot
"""
import requests
import json
from typing import Dict, Any, Optional
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from src.config.settings import config

class Web3LLMGateway(BaseChatModel):
    """
    Advanced LLM Gateway with Web3-specific optimizations
    """
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Store configuration in a way that doesn't conflict with BaseChatModel
        self._api_key = config.llm.api_key
        self._base_url = config.llm.base_url
        self._timeout = config.llm.timeout
        self._max_retries = config.llm.max_retries
        
    def _generate(
        self, 
        messages: list[BaseMessage], 
        stop: Optional[list[str]] = None,
        run_manager = None,
        **kwargs: Any,
    ) -> ChatResult:
        """Generate response using the LLM Gateway"""
        
        # Extract the latest message content
        prompt_text = messages[-1].content if messages else ""
        
        # Prepare headers with Web3 context
        headers = {
            "X-API-Key": self._api_key,
            "Content-Type": "application/json",
            "X-Web3-Context": "quantumchain-protocol",
            "X-Request-ID": f"web3-rag-{hash(prompt_text) % 10000}"
        }
        
        # Prepare payload according to LLM Gateway API format
        payload = {
            "prompt": prompt_text
        }
        
        # Make request with retry logic
        for attempt in range(self._max_retries):
            try:
                response = requests.post(
                    f"{self._base_url}/api/v1/execute",
                    headers=headers,
                    json=payload,
                    timeout=self._timeout
                )
                response.raise_for_status()
                
                data = response.json()
                
                if "text_content" in data:
                    # Create AI message with metadata from LLM Gateway response
                    ai_message = AIMessage(
                        content=data["text_content"],
                        additional_kwargs={
                            "request_id": data.get("request_id", headers["X-Request-ID"]),
                            "provider_used": data.get("provider_used", "unknown"),
                            "tokens_used": data.get("tokens_used", 0),
                            "cost_usd": data.get("cost_usd", 0.0),
                            "latency_ms": data.get("latency_ms", 0),
                            "context_id_out": data.get("context_id_out", ""),
                            "attempt": attempt + 1
                        }
                    )
                    
                    generation = ChatGeneration(message=ai_message)
                    return ChatResult(generations=[generation])
                else:
                    raise ValueError(f"Invalid response format: {data}")
                    
            except requests.exceptions.Timeout:
                if attempt == self._max_retries - 1:
                    raise ConnectionError(f"LLM Gateway timeout after {self._max_retries} attempts")
                continue
                
            except requests.exceptions.RequestException as e:
                if attempt == self._max_retries - 1:
                    raise ConnectionError(f"LLM Gateway connection failed: {e}")
                continue
                
            except Exception as e:
                if attempt == self._max_retries - 1:
                    raise RuntimeError(f"LLM Gateway error: {e}")
                continue
        
        raise RuntimeError("All retry attempts failed")
    
    @property
    def _llm_type(self) -> str:
        return "web3_llm_gateway"
    
    @property
    def _identifying_params(self) -> Dict[str, Any]:
        return {
            "base_url": self._base_url,
            "timeout": self._timeout,
            "max_retries": self._max_retries,
            "chain_id": config.web3.chain_id
        }
