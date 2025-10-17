#!/usr/bin/env python3
"""
QuantumChain Protocol RAG Bot
Advanced Web3 AI Assistant with LangGraph

Main entry point for the Web3 RAG Discord Bot
Supports both Discord bot and health monitoring server
"""

import sys
import asyncio
import os
import signal
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

# Add src to Python path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.agents.discord_bot import Web3DiscordBot
from src.api.server import start_server

class BotManager:
    """Manages both Discord bot and health server"""
    
    def __init__(self):
        self.discord_bot = None
        self.health_server_task = None
        self.executor = ThreadPoolExecutor(max_workers=2)
        self.running = False
    
    async def start_health_server(self):
        """Start the health monitoring server"""
        try:
            print("🏥 Starting health monitoring server...")
            await start_server(port=8001)
        except Exception as e:
            print(f"❌ Health server error: {e}")
    
    async def start_discord_bot(self):
        """Start the Discord bot"""
        try:
            print("🤖 Starting Discord bot...")
            self.discord_bot = Web3DiscordBot()
            # Don't await here - we'll run it concurrently
            return self.discord_bot
        except Exception as e:
            print(f"❌ Discord bot error: {e}")
            raise
    
    async def start_all(self):
        """Start both services"""
        self.running = True
        
        # Start health server in background
        self.health_server_task = asyncio.create_task(self.start_health_server())
        
        # Wait a moment for health server to start
        await asyncio.sleep(2)
        
        # Start Discord bot
        self.discord_bot = await self.start_discord_bot()
        
        # Run Discord bot concurrently with health server
        discord_task = asyncio.create_task(self.discord_bot.run())
        
        # Wait for either task to complete
        try:
            await asyncio.gather(self.health_server_task, discord_task)
        except Exception as e:
            print(f"❌ Service error: {e}")
            # Cancel both tasks
            self.health_server_task.cancel()
            discord_task.cancel()
            raise
    
    def stop_all(self):
        """Stop all services"""
        print("🛑 Stopping all services...")
        self.running = False
        
        if self.health_server_task:
            self.health_server_task.cancel()
        
        if self.discord_bot:
            asyncio.create_task(self.discord_bot.client.close())

def signal_handler(signum, frame):
    """Handle shutdown signals"""
    print(f"\n🛑 Received signal {signum}, shutting down...")
    if 'bot_manager' in globals():
        bot_manager.stop_all()
    sys.exit(0)

async def main():
    """Main entry point"""
    global bot_manager
    
    # Set up signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Check if we should run in health-only mode
    if os.getenv("HEALTH_ONLY", "false").lower() == "true":
        print("🏥 Running in health-only mode...")
        await start_server(port=8000)
        return
    
    # Check if we should run in bot-only mode
    if os.getenv("BOT_ONLY", "false").lower() == "true":
        print("🤖 Running in bot-only mode...")
        bot = Web3DiscordBot()
        await bot.run()
        return
    
    # Run both services
    print("🚀 Starting RAG Discord Bot with health monitoring...")
    bot_manager = BotManager()
    await bot_manager.start_all()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        sys.exit(1)
