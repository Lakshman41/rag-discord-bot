import os
import discord
import requests
from dotenv import load_dotenv

load_dotenv() # Load environment variables from .env file

# --- Configuration ---
DISCORD_BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN")
N8N_WEBHOOK_URL = os.getenv("N8N_WEBHOOK_URL") # The Test URL from your n8n Webhook node
TARGET_CHANNEL_ID = int(os.getenv("DISCORD_TARGET_CHANNEL_ID")) # The ID of the channel your bot should monitor

if not DISCORD_BOT_TOKEN or not N8N_WEBHOOK_URL or not TARGET_CHANNEL_ID:
    print("Error: Missing one or more environment variables (DISCORD_BOT_TOKEN, N8N_WEBHOOK_URL, DISCORD_TARGET_CHANNEL_ID).")
    print("Please ensure your .env file is correctly configured.")
    exit()

# --- Discord Bot Setup ---
intents = discord.Intents.default()
intents.message_content = True # Enable the message content intent

client = discord.Client(intents=intents)

@client.event
async def on_ready():
    print(f'Logged in as {client.user}')

@client.event
async def on_message(message):
    # Ignore messages from the bot itself to prevent loops
    if message.author == client.user:
        return
    
    # Only process messages in the target channel
    if message.channel.id != TARGET_CHANNEL_ID:
        return

    print(f"Received message in target channel from {message.author}: {message.content}")

    # Prepare payload for n8n webhook
    payload = {
        "user_question": message.content,
        "discord_channel_id": str(message.channel.id),
        "discord_message_id": str(message.id),
        "discord_guild_id": str(message.guild.id) if message.guild else None,
        "discord_author_id": str(message.author.id)
    }
    
    try:
        # Send message content to n8n webhook
        print(f"Sending payload to n8n webhook: {payload}")
        webhook_response = requests.post(N8N_WEBHOOK_URL, json=payload, timeout=30)
        webhook_response.raise_for_status() # Raise an exception for HTTP errors

        # n8n should respond with the bot's answer
        n8n_data = webhook_response.json()
        bot_response_text = n8n_data.get("response", "Sorry, I couldn't get a response from the AI at this time.")
        
        await message.channel.send(bot_response_text)
        print(f"Bot responded: {bot_response_text}")

    except requests.exceptions.RequestException as e:
        print(f"Error sending to n8n webhook or receiving response: {e}")
        await message.channel.send("My apologies, I'm having trouble connecting to my brain right now. Please try again later.")
    except Exception as e:
        print(f"An unexpected error occurred in Discord bot: {e}")
        await message.channel.send("An unexpected error occurred. Please contact support.")

client.run(DISCORD_BOT_TOKEN)
