import discord
from discord.ext import commands
import os
from dotenv import load_dotenv


# ================== CONFIG ==================
load_dotenv()

TOKEN = os.getenv("DISCORD_BOT_TOKEN")
if not TOKEN:
    raise ValueError("DISCORD_BOT_TOKEN not found in .env")

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")
    channel = discord.utils.get(bot.get_all_channels(), name="general")
    if channel:
        await channel.send("✅ FileLocker bot is online!")

bot.run(TOKEN)
