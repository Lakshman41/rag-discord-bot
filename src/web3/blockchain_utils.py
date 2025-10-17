"""
Web3 blockchain utilities and helpers
"""
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
from datetime import datetime
import json

@dataclass
class TransactionInfo:
    """Transaction information structure"""
    hash: str
    block_number: int
    from_address: str
    to_address: str
    value: str
    gas_used: int
    gas_price: int
    timestamp: datetime
    status: str

@dataclass
class TokenInfo:
    """Token information structure"""
    address: str
    symbol: str
    name: str
    decimals: int
    total_supply: str
    price_usd: Optional[float] = None
    market_cap: Optional[float] = None

class Web3BlockchainUtils:
    """
    Advanced Web3 blockchain utilities
    """
    
    def __init__(self, rpc_url: str, chain_id: int):
        self.rpc_url = rpc_url
        self.chain_id = chain_id
        self.chain_name = self._get_chain_name(chain_id)
    
    def _get_chain_name(self, chain_id: int) -> str:
        """Get chain name from chain ID"""
        chain_names = {
            1: "Ethereum Mainnet",
            5: "Goerli Testnet",
            137: "Polygon",
            56: "BSC",
            42161: "Arbitrum",
            10: "Optimism"
        }
        return chain_names.get(chain_id, f"Chain {chain_id}")
    
    def get_chain_info(self) -> Dict[str, Any]:
        """Get current chain information"""
        return {
            "chain_id": self.chain_id,
            "chain_name": self.chain_name,
            "rpc_url": self.rpc_url,
            "is_mainnet": self.chain_id == 1
        }
    
    def format_address(self, address: str) -> str:
        """Format Ethereum address for display"""
        if not address or len(address) != 42:
            return address
        return f"{address[:6]}...{address[-4:]}"
    
    def format_token_amount(self, amount: str, decimals: int) -> str:
        """Format token amount with proper decimal places"""
        try:
            amount_float = float(amount) / (10 ** decimals)
            return f"{amount_float:,.6f}".rstrip('0').rstrip('.')
        except (ValueError, TypeError):
            return amount
    
    def calculate_gas_cost(self, gas_used: int, gas_price: int) -> str:
        """Calculate gas cost in ETH"""
        try:
            cost_wei = gas_used * gas_price
            cost_eth = cost_wei / 1e18
            return f"{cost_eth:.6f} ETH"
        except (ValueError, TypeError):
            return "Unknown"
    
    def is_contract_address(self, address: str) -> bool:
        """Check if address is a contract (simplified check)"""
        # This is a simplified check - in reality, you'd query the blockchain
        return address and address.startswith('0x') and len(address) == 42
    
    def get_transaction_summary(self, tx_info: TransactionInfo) -> str:
        """Generate human-readable transaction summary"""
        return f"""
        Transaction: {self.format_address(tx_info.hash)}
        From: {self.format_address(tx_info.from_address)}
        To: {self.format_address(tx_info.to_address)}
        Value: {self.format_token_amount(tx_info.value, 18)} ETH
        Gas Cost: {self.calculate_gas_cost(tx_info.gas_used, tx_info.gas_price)}
        Status: {tx_info.status}
        Block: {tx_info.block_number}
        """
    
    def get_token_summary(self, token_info: TokenInfo) -> str:
        """Generate human-readable token summary"""
        price_info = ""
        if token_info.price_usd:
            price_info = f"Price: ${token_info.price_usd:.4f}"
            if token_info.market_cap:
                price_info += f" | Market Cap: ${token_info.market_cap:,.0f}"
        
        return f"""
        Token: {token_info.name} ({token_info.symbol})
        Address: {self.format_address(token_info.address)}
        Decimals: {token_info.decimals}
        Total Supply: {self.format_token_amount(token_info.total_supply, token_info.decimals)}
        {price_info}
        """
    
    def validate_address(self, address: str) -> bool:
        """Validate Ethereum address format"""
        if not address:
            return False
        return (
            address.startswith('0x') and 
            len(address) == 42 and 
            all(c in '0123456789abcdefABCDEF' for c in address[2:])
        )
    
    def get_network_fees(self) -> Dict[str, Any]:
        """Get current network fee information (mock data)"""
        # In a real implementation, this would query the network
        return {
            "slow": {"gas_price": 20000000000, "time": "~5 minutes"},
            "standard": {"gas_price": 25000000000, "time": "~2 minutes"},
            "fast": {"gas_price": 30000000000, "time": "~30 seconds"}
        }
    
    def get_defi_protocols(self) -> List[Dict[str, str]]:
        """Get list of popular DeFi protocols"""
        return [
            {"name": "Uniswap", "category": "DEX", "description": "Decentralized exchange"},
            {"name": "Compound", "category": "Lending", "description": "Lending protocol"},
            {"name": "Aave", "category": "Lending", "description": "Lending and borrowing"},
            {"name": "Curve", "category": "DEX", "description": "Stablecoin exchange"},
            {"name": "Yearn", "category": "Yield", "description": "Yield farming aggregator"},
            {"name": "SushiSwap", "category": "DEX", "description": "AMM and yield farming"},
            {"name": "Balancer", "category": "DEX", "description": "Automated market maker"},
            {"name": "MakerDAO", "category": "Stablecoin", "description": "DAI stablecoin protocol"}
        ]
