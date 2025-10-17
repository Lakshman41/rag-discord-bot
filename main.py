#!/usr/bin/env python3
"""
QuantumChain Protocol RAG Bot
Advanced Web3 AI Assistant with LangGraph

Main entry point for the Web3 RAG Discord Bot
"""

import sys
import asyncio
from pathlib import Path

# Add src to Python path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.agents.discord_bot import main

if __name__ == "__main__":
    main()
