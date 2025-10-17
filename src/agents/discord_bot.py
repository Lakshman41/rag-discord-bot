"""
Advanced Discord Bot with LangGraph workflow integration
"""
import discord
import asyncio
import os
import fcntl
import signal
import sys
from typing import Optional
from datetime import datetime

from src.agents.langgraph_workflow import Web3LangGraphWorkflow
from src.config.settings import config

class Web3DiscordBot:
    """
    Advanced Discord Bot for Web3 RAG assistance
    """
    
    def __init__(self):
        # Create intents with message content enabled
        intents = discord.Intents.default()
        intents.message_content = True
        self.client = discord.Client(intents=intents)
        self.workflow = Web3LangGraphWorkflow()
        self.setup_events()
        self.processed_messages = set()  # Track processed messages to prevent duplicates
        self.max_processed_messages = 1000  # Limit to prevent memory issues
        self.user_last_message_time = {}  # Track last message time per user for rate limiting
        self.lock_file = None  # Process lock file
        
        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def setup_events(self):
        """Setup Discord bot events"""
        self.client.event(self.on_ready)
        self.client.event(self.on_message)
        self.client.event(self.on_error)
    
    async def on_ready(self):
        """Called when bot is ready"""
        print(f'🤖 Web3 RAG Bot logged in as {self.client.user}')
        print(f'📡 Monitoring channel ID: {config.discord.target_channel_id}')
        print(f'🔗 Chain: {self.workflow.blockchain_utils.chain_name}')
        print(f'📊 DeFi protocols loaded: {len(self.workflow.defi_analyzer.protocols)}')
        
        # Set bot presence
        await self.client.change_presence(
            activity=discord.Activity(
                type=discord.ActivityType.listening, 
                name="to Web3 questions"
            )
        )
        
        print("✅ Web3 RAG Bot is ready!")
    
    async def on_message(self, message):
        """Handle incoming messages"""
        print(f"🔍 MESSAGE RECEIVED from {message.author} in channel {message.channel.id}: {message.content}")
        
        # Ignore bot messages
        if message.author == self.client.user:
            print("❌ Ignoring bot message")
            return
        
        # Check if message is in target channel
        if message.channel.id != config.discord.target_channel_id:
            print(f"❌ Wrong channel - Expected: {config.discord.target_channel_id}, Got: {message.channel.id}")
            return
        
        # Check if message is empty or too long
        if not message.content or not message.content.strip():
            print("❌ Empty message, skipping")
            return
        
        if len(message.content) > 2000:  # Discord message limit
            print("❌ Message too long, skipping")
            return
        
        # Rate limiting - prevent users from spamming
        user_id = str(message.author.id)
        current_time = datetime.now().timestamp()
        if user_id in self.user_last_message_time:
            time_diff = current_time - self.user_last_message_time[user_id]
            if time_diff < 2.0:  # 2 second cooldown between messages from same user
                print(f"❌ Rate limited - user {message.author} sent message too quickly")
                return
        
        self.user_last_message_time[user_id] = current_time
        
        # Check if message was already processed (prevent duplicates)
        message_id = f"{message.id}_{message.author.id}_{message.channel.id}"
        if message_id in self.processed_messages:
            print("❌ Message already processed, skipping")
            return
        
        # Add message to processed set BEFORE processing to prevent race conditions
        self.processed_messages.add(message_id)
        
        # Clean up old processed messages if set gets too large
        if len(self.processed_messages) > self.max_processed_messages:
            # Keep only the most recent 500 messages
            self.processed_messages = set(list(self.processed_messages)[-500:])
            print(f"🧹 Cleaned up processed messages, now tracking {len(self.processed_messages)} messages")
        
        print(f"✅ Processing message from {message.author}: {message.content}")
        
        try:
            # Show typing indicator
            async with message.channel.typing():
                print(f"🔄 Starting workflow for: {message.content}")
                
                response = await self.workflow.process_message(
                    message=message.content,
                    user_id=str(message.author.id),
                    channel_id=str(message.channel.id)
                )
                
                print(f"📊 Workflow completed - Response length: {len(response)}")
                print(f"📝 Full response: {response}")
                
                # Send response with rate limiting protection
                print(f"🚀 SENDING RESPONSE: {response}")
                await message.channel.send(response)
                print(f"✅ Bot responded: {response[:100]}...")
            
        except Exception as e:
            print(f"❌ Error processing message: {e}")
            # Don't send error message to avoid more rate limits
            print("⚠️ Skipping error message to avoid rate limits")
    
    async def on_error(self, event, *args, **kwargs):
        """Handle errors"""
        print(f"❌ Discord bot error in {event}: {args}")
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        print(f"\n🛑 Received signal {signum}, shutting down gracefully...")
        self._release_lock()
        sys.exit(0)
    
    def _acquire_lock(self):
        """Acquire process lock to prevent multiple instances"""
        lock_file_path = "/tmp/web3_rag_bot.lock"
        try:
            # Check if lock file exists and contains a valid PID
            if os.path.exists(lock_file_path):
                try:
                    with open(lock_file_path, 'r') as f:
                        pid_str = f.read().strip()
                        if pid_str and pid_str.isdigit():
                            pid = int(pid_str)
                            # Check if the process is actually running
                            try:
                                os.kill(pid, 0)  # This will raise an exception if process doesn't exist
                                print(f"❌ Another instance of the bot is already running! (PID: {pid})")
                                print("   Please stop the existing instance first with: ./stop_bot.sh")
                                return False
                            except (OSError, ProcessLookupError):
                                # Process doesn't exist, remove stale lock file
                                print(f"🧹 Removing stale lock file (PID {pid} not running)")
                                os.unlink(lock_file_path)
                except (IOError, ValueError):
                    # Lock file is corrupted, remove it
                    print("🧹 Removing corrupted lock file")
                    os.unlink(lock_file_path)
            
            # Create new lock file
            self.lock_file = open(lock_file_path, 'w')
            fcntl.flock(self.lock_file.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            self.lock_file.write(str(os.getpid()))
            self.lock_file.flush()
            print("🔒 Process lock acquired successfully")
            return True
        except (IOError, OSError) as e:
            print(f"❌ Lock acquisition failed: {e}")
            print("   Please stop the existing instance first with: ./stop_bot.sh")
            return False
    
    def _release_lock(self):
        """Release process lock"""
        if self.lock_file:
            try:
                fcntl.flock(self.lock_file.fileno(), fcntl.LOCK_UN)
                self.lock_file.close()
                os.unlink("/tmp/web3_rag_bot.lock")
                print("🔓 Process lock released")
            except (IOError, OSError):
                pass
    
    async def run(self):
        """Start the Discord bot asynchronously"""
        print("🔍 Starting bot initialization...")
        
        if not config.discord.bot_token:
            print("❌ DISCORD_BOT_TOKEN not found in environment variables")
            raise ValueError("DISCORD_BOT_TOKEN not found in environment variables")
        
        print("✅ Discord bot token found")
        
        # Acquire process lock
        print("🔒 Attempting to acquire process lock...")
        if not self._acquire_lock():
            print("❌ Failed to acquire process lock, exiting")
            return
        
        print("🚀 Starting Web3 RAG Discord Bot...")
        try:
            print("🔗 Connecting to Discord...")
            await self.client.start(config.discord.bot_token)
        except Exception as e:
            print(f"❌ Bot error: {e}")
            raise
        finally:
            print("🧹 Cleaning up...")
            self._release_lock()
    
    async def close(self):
        """Close the bot gracefully"""
        await self.client.close()
        print("👋 Web3 RAG Bot closed")

def main():
    """Main entry point"""
    try:
        bot = Web3DiscordBot()
        bot.run()
    except KeyboardInterrupt:
        print("\n👋 Shutting down Web3 RAG Bot...")
    except Exception as e:
        print(f"❌ Fatal error: {e}")

if __name__ == "__main__":
    main()
