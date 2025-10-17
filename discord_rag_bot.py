import os
import discord
import requests
from dotenv import load_dotenv

load_dotenv()

# --- Configuration ---
DISCORD_BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN")
TARGET_CHANNEL_ID = int(os.getenv("DISCORD_TARGET_CHANNEL_ID"))
RAG_SERVER_URL = "http://localhost:5001/rag"  # Your local RAG server

if not DISCORD_BOT_TOKEN or not TARGET_CHANNEL_ID:
    print("Error: Missing environment variables (DISCORD_BOT_TOKEN, DISCORD_TARGET_CHANNEL_ID).")
    exit()

# --- Discord Bot Setup ---
intents = discord.Intents.default()
intents.message_content = True

client = discord.Client(intents=intents)

@client.event
async def on_ready():
    print(f'🤖 RAG Discord Bot is ready!')
    print(f'📱 Logged in as: {client.user}')
    print(f'🆔 Bot ID: {client.user.id}')
    print(f'📺 Monitoring channel: {TARGET_CHANNEL_ID}')
    print(f'🧠 RAG Server: {RAG_SERVER_URL}')

@client.event
async def on_message(message):
    # Ignore messages from the bot itself
    if message.author == client.user:
        return
    
    # Only process messages in the target channel
    if message.channel.id != TARGET_CHANNEL_ID:
        return

    print(f"📨 Received message: {message.content}")

    # Prepare payload for RAG server
    payload = {
        "question": message.content,
        "channel_id": str(message.channel.id)
    }
    
    try:
        # Send to RAG server
        print(f"🔄 Sending to RAG server...")
        response = requests.post(RAG_SERVER_URL, json=payload, timeout=30)
        response.raise_for_status()
        
        # Get the response
        data = response.json()
        bot_response = data.get("response", "Sorry, I couldn't generate a response.")
        
        # Send response to Discord
        await message.channel.send(bot_response)
        print(f"✅ Bot responded: {bot_response[:100]}...")

    except requests.exceptions.RequestException as e:
        print(f"❌ Error connecting to RAG server: {e}")
        await message.channel.send("My apologies, I'm having trouble connecting to my AI brain right now. Please try again later.")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        await message.channel.send("An unexpected error occurred. Please contact support.")

if __name__ == "__main__":
    print("🚀 Starting RAG Discord Bot...")
    print("📋 Make sure your RAG server is running on http://localhost:5001")
    client.run(DISCORD_BOT_TOKEN)
