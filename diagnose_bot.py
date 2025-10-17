import discord
import os
import asyncio
from dotenv import load_dotenv

load_dotenv()

DISCORD_BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN")
TARGET_CHANNEL_ID = int(os.getenv("DISCORD_TARGET_CHANNEL_ID"))

print("🔍 Discord Bot Diagnostic Tool")
print("=" * 40)

# Check environment variables
print(f"✅ Bot Token: {'Set' if DISCORD_BOT_TOKEN else '❌ Missing'}")
print(f"✅ Channel ID: {TARGET_CHANNEL_ID}")

# Set up intents
intents = discord.Intents.default()
intents.message_content = True

client = discord.Client(intents=intents)

@client.event
async def on_ready():
    print(f"\n🎉 Bot Connected Successfully!")
    print(f"📱 Bot Name: {client.user}")
    print(f"🆔 Bot ID: {client.user.id}")
    print(f"🌐 Connection Status: {'Online' if not client.is_closed() else 'Offline'}")
    
    # Set presence to make sure bot shows as online
    await client.change_presence(
        status=discord.Status.online,
        activity=discord.Game(name="RAG Assistant")
    )
    print(f"🔄 Set bot status to online with activity")
    
    # Check guilds
    print(f"\n🏠 Bot is in {len(client.guilds)} guild(s):")
    for guild in client.guilds:
        print(f"  - {guild.name} (ID: {guild.id})")
        
        # Check if this is the target guild
        if str(TARGET_CHANNEL_ID) in [str(ch.id) for ch in guild.channels]:
            print(f"    ✅ Target channel found in this guild")
            channel = guild.get_channel(TARGET_CHANNEL_ID)
            if channel:
                print(f"    📺 Channel: {channel.name}")
                print(f"    🔐 Bot permissions in channel:")
                perms = channel.permissions_for(guild.me)
                print(f"      - Read Messages: {perms.read_messages}")
                print(f"      - Send Messages: {perms.send_messages}")
                print(f"      - Read Message History: {perms.read_message_history}")
        else:
            print(f"    ❌ Target channel not found in this guild")
    
    print(f"\n✅ Bot should now be visible as ONLINE in Discord!")
    print(f"💡 Try sending a message in the target channel to test.")
    
    # Keep bot running for 30 seconds
    await asyncio.sleep(30)
    await client.close()

@client.event
async def on_message(message):
    if message.author == client.user:
        return
    
    if message.channel.id == TARGET_CHANNEL_ID:
        print(f"📨 Message received: {message.content}")
        await message.channel.send("🤖 Bot is online and working!")

if __name__ == "__main__":
    if not DISCORD_BOT_TOKEN:
        print("❌ Error: DISCORD_BOT_TOKEN not found!")
        exit(1)
    
    print("🚀 Starting bot diagnostic...")
    try:
        client.run(DISCORD_BOT_TOKEN)
    except discord.LoginFailure:
        print("❌ Error: Invalid bot token!")
    except Exception as e:
        print(f"❌ Error: {e}")
