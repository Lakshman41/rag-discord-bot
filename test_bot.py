import discord
import os
import asyncio
from dotenv import load_dotenv

load_dotenv()

# Bot configuration
DISCORD_BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN")
TARGET_CHANNEL_ID = int(os.getenv("DISCORD_TARGET_CHANNEL_ID"))

# Set up intents
intents = discord.Intents.default()
intents.message_content = True

client = discord.Client(intents=intents)

@client.event
async def on_ready():
    print(f'✅ Bot is ready!')
    print(f'📱 Logged in as: {client.user}')
    print(f'🆔 Bot ID: {client.user.id}')
    print(f'🌐 Bot is online: {not client.is_closed()}')
    print(f'📊 Bot is connected: {not client.is_closed()}')
    print(f'🎮 Bot user: {client.user}')
    
    # Set bot status to online and add activity
    await client.change_presence(
        status=discord.Status.online,
        activity=discord.Activity(type=discord.ActivityType.listening, name="to your questions")
    )
    print(f'🔄 Status updated to online with activity')
    
    # Check if bot is in the target guild
    guild = client.get_guild(1428281280411336747)  # Replace with your guild ID if different
    if guild:
        print(f'🏠 Bot is in guild: {guild.name}')
        channel = guild.get_channel(TARGET_CHANNEL_ID)
        if channel:
            print(f'📺 Bot can see target channel: {channel.name}')
        else:
            print(f'❌ Bot cannot see target channel with ID: {TARGET_CHANNEL_ID}')
    else:
        print(f'❌ Bot is not in the expected guild')

@client.event
async def on_message(message):
    if message.author == client.user:
        return
    
    if message.channel.id == TARGET_CHANNEL_ID:
        print(f'📨 Received message: {message.content}')
        await message.channel.send("🤖 Bot is online and responding!")

if __name__ == "__main__":
    if not DISCORD_BOT_TOKEN:
        print("❌ Error: DISCORD_BOT_TOKEN not found in environment variables")
        exit(1)
    
    print("🚀 Starting Discord bot...")
    try:
        client.run(DISCORD_BOT_TOKEN)
    except discord.LoginFailure:
        print("❌ Error: Invalid bot token")
    except Exception as e:
        print(f"❌ Error: {e}")
