"""
DeFi protocol analysis and monitoring utilities
"""
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from datetime import datetime, timedelta
import json

@dataclass
class ProtocolMetrics:
    """DeFi protocol metrics"""
    name: str
    tvl: float  # Total Value Locked
    volume_24h: float
    fees_24h: float
    users_24h: int
    apy: float
    risk_score: int  # 1-10 scale
    last_updated: datetime

@dataclass
class YieldOpportunity:
    """Yield farming opportunity"""
    protocol: str
    token_pair: str
    apy: float
    tvl: float
    risk_level: str
    min_deposit: float
    lock_period: Optional[int]  # days

class DeFiAnalyzer:
    """
    Advanced DeFi protocol analyzer
    """
    
    def __init__(self):
        self.protocols = self._initialize_protocols()
        self.risk_factors = self._initialize_risk_factors()
    
    def _initialize_protocols(self) -> Dict[str, Dict[str, Any]]:
        """Initialize DeFi protocols data"""
        return {
            "quantumchain": {
                "name": "QuantumChain Protocol",
                "category": "Cross-chain",
                "description": "Next-generation cross-chain DeFi protocol",
                "features": ["Cross-chain swaps", "Yield farming", "Governance", "Staking"],
                "tokens": ["QCP", "QCT"],
                "chains": ["Ethereum", "Polygon", "BSC", "Arbitrum"],
                "launch_date": "2024-01-15",
                "audit_status": "Audited by CertiK",
                "risk_level": "Medium"
            },
            "uniswap": {
                "name": "Uniswap",
                "category": "DEX",
                "description": "Decentralized exchange protocol",
                "features": ["AMM", "Liquidity mining", "Governance"],
                "tokens": ["UNI"],
                "chains": ["Ethereum", "Polygon", "Arbitrum", "Optimism"],
                "launch_date": "2018-11-02",
                "audit_status": "Multiple audits",
                "risk_level": "Low"
            },
            "aave": {
                "name": "Aave",
                "category": "Lending",
                "description": "Decentralized lending protocol",
                "features": ["Lending", "Borrowing", "Flash loans", "Governance"],
                "tokens": ["AAVE"],
                "chains": ["Ethereum", "Polygon", "Avalanche"],
                "launch_date": "2020-01-08",
                "audit_status": "Multiple audits",
                "risk_level": "Low"
            }
        }
    
    def _initialize_risk_factors(self) -> Dict[str, int]:
        """Initialize risk scoring factors"""
        return {
            "audit_status": {"audited": 1, "unaudited": 5, "partially_audited": 3},
            "tvl": {"high": 1, "medium": 3, "low": 5},
            "age": {"established": 1, "new": 3, "experimental": 5},
            "governance": {"decentralized": 1, "semi_centralized": 3, "centralized": 5}
        }
    
    def analyze_protocol(self, protocol_name: str) -> Dict[str, Any]:
        """Analyze a specific DeFi protocol"""
        if protocol_name.lower() not in self.protocols:
            return {"error": f"Protocol {protocol_name} not found"}
        
        protocol = self.protocols[protocol_name.lower()]
        
        # Calculate risk score
        risk_score = self._calculate_risk_score(protocol)
        
        # Generate analysis
        analysis = {
            "protocol_info": protocol,
            "risk_analysis": {
                "risk_score": risk_score,
                "risk_level": self._get_risk_level(risk_score),
                "recommendations": self._get_risk_recommendations(risk_score)
            },
            "features_analysis": self._analyze_features(protocol),
            "compatibility": self._check_compatibility(protocol),
            "last_updated": datetime.now().isoformat()
        }
        
        return analysis
    
    def _calculate_risk_score(self, protocol: Dict[str, Any]) -> int:
        """Calculate risk score for a protocol"""
        score = 0
        
        # Audit status
        audit_status = protocol.get("audit_status", "unaudited").lower()
        if "audited" in audit_status:
            score += 1
        elif "partially" in audit_status:
            score += 3
        else:
            score += 5
        
        # Age factor (simplified)
        launch_date = protocol.get("launch_date", "2024-01-01")
        launch_year = int(launch_date.split("-")[0])
        current_year = datetime.now().year
        
        if current_year - launch_year >= 3:
            score += 1  # Established
        elif current_year - launch_year >= 1:
            score += 3  # New
        else:
            score += 5  # Experimental
        
        # Governance (simplified)
        if "governance" in protocol.get("features", []):
            score += 1  # Has governance
        else:
            score += 3  # No governance
        
        return min(score, 10)  # Cap at 10
    
    def _get_risk_level(self, score: int) -> str:
        """Get risk level from score"""
        if score <= 3:
            return "Low Risk"
        elif score <= 6:
            return "Medium Risk"
        else:
            return "High Risk"
    
    def _get_risk_recommendations(self, score: int) -> List[str]:
        """Get risk-based recommendations"""
        if score <= 3:
            return [
                "Protocol appears safe for investment",
                "Consider diversifying across multiple protocols",
                "Monitor for any security updates"
            ]
        elif score <= 6:
            return [
                "Exercise caution when investing",
                "Start with small amounts",
                "Monitor protocol updates closely",
                "Consider insurance options"
            ]
        else:
            return [
                "High risk - invest only what you can afford to lose",
                "Wait for more audits and community feedback",
                "Consider alternatives with lower risk",
                "Never invest more than 1-2% of portfolio"
            ]
    
    def _analyze_features(self, protocol: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze protocol features"""
        features = protocol.get("features", [])
        
        analysis = {
            "core_features": [],
            "advanced_features": [],
            "governance_features": [],
            "security_features": []
        }
        
        feature_categories = {
            "core_features": ["AMM", "Lending", "Borrowing", "Staking"],
            "advanced_features": ["Flash loans", "Cross-chain", "Yield farming", "Liquidity mining"],
            "governance_features": ["Governance", "Voting", "Proposals"],
            "security_features": ["Audit", "Insurance", "Multi-sig"]
        }
        
        for feature in features:
            for category, keywords in feature_categories.items():
                if any(keyword.lower() in feature.lower() for keyword in keywords):
                    analysis[category].append(feature)
                    break
        
        return analysis
    
    def _check_compatibility(self, protocol: Dict[str, Any]) -> Dict[str, Any]:
        """Check protocol compatibility with different chains"""
        chains = protocol.get("chains", [])
        
        return {
            "supported_chains": chains,
            "chain_count": len(chains),
            "multi_chain": len(chains) > 1,
            "ethereum_compatible": "Ethereum" in chains,
            "layer2_support": any(chain in ["Polygon", "Arbitrum", "Optimism"] for chain in chains)
        }
    
    def get_yield_opportunities(self, risk_tolerance: str = "medium") -> List[YieldOpportunity]:
        """Get yield farming opportunities based on risk tolerance"""
        # Mock data - in reality, this would query live DeFi data
        opportunities = [
            YieldOpportunity(
                protocol="QuantumChain",
                token_pair="QCP/ETH",
                apy=12.5,
                tvl=5000000,
                risk_level="Medium",
                min_deposit=100,
                lock_period=30
            ),
            YieldOpportunity(
                protocol="Uniswap",
                token_pair="USDC/ETH",
                apy=8.2,
                tvl=15000000,
                risk_level="Low",
                min_deposit=50,
                lock_period=None
            ),
            YieldOpportunity(
                protocol="Aave",
                token_pair="USDC",
                apy=6.8,
                tvl=25000000,
                risk_level="Low",
                min_deposit=25,
                lock_period=None
            )
        ]
        
        # Filter by risk tolerance
        risk_filter = {
            "low": ["Low"],
            "medium": ["Low", "Medium"],
            "high": ["Low", "Medium", "High"]
        }
        
        allowed_risks = risk_filter.get(risk_tolerance.lower(), ["Low", "Medium"])
        return [opp for opp in opportunities if opp.risk_level in allowed_risks]
    
    def compare_protocols(self, protocol_names: List[str]) -> Dict[str, Any]:
        """Compare multiple DeFi protocols"""
        if len(protocol_names) < 2:
            return {"error": "Need at least 2 protocols to compare"}
        
        comparisons = {}
        
        for name in protocol_names:
            analysis = self.analyze_protocol(name)
            if "error" not in analysis:
                comparisons[name] = analysis
        
        # Generate comparison summary
        summary = {
            "protocols_compared": list(comparisons.keys()),
            "risk_comparison": {
                name: data["risk_analysis"]["risk_score"] 
                for name, data in comparisons.items()
            },
            "feature_comparison": {
                name: len(data["features_analysis"]["core_features"])
                for name, data in comparisons.items()
            },
            "recommendations": self._generate_comparison_recommendations(comparisons)
        }
        
        return {
            "comparisons": comparisons,
            "summary": summary
        }
    
    def _generate_comparison_recommendations(self, comparisons: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on protocol comparison"""
        recommendations = []
        
        risk_scores = [data["risk_analysis"]["risk_score"] for data in comparisons.values()]
        min_risk = min(risk_scores)
        max_risk = max(risk_scores)
        
        if max_risk - min_risk > 3:
            recommendations.append("Significant risk difference between protocols - consider risk tolerance")
        
        if all(score <= 3 for score in risk_scores):
            recommendations.append("All protocols are low risk - focus on yield and features")
        
        if all(score >= 7 for score in risk_scores):
            recommendations.append("All protocols are high risk - consider more established alternatives")
        
        return recommendations
