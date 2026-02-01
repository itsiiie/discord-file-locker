import discord
from discord.ext import commands
import os
import sqlite3
import hashlib
import time
import random
from datetime import datetime
from dotenv import load_dotenv


# ================== CONFIG ==================
load_dotenv()

TOKEN = os.getenv("DISCORD_BOT_TOKEN")
if not TOKEN:
    raise ValueError("DISCORD_BOT_TOKEN not found in .env")



UPLOAD_DIR = "upload"
DB_PATH = "metadata/files.db"
MAX_FILE_SIZE = 25 * 1024 * 1024  # 25 MB
MIN_DELAY = 12
MAX_DELAY = 20

# ============================================

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)


# ---------- DATABASE ----------

def init_db():
    os.makedirs("metadata", exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS files (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT,
            hash TEXT UNIQUE,
            channel TEXT,
            discord_url TEXT,
            uploaded_at TEXT
        )
    """)
    conn.commit()
    conn.close()


def is_already_uploaded(file_hash_value):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM files WHERE hash = ?", (file_hash_value,))
    exists = cur.fetchone() is not None
    conn.close()
    return exists


# ---------- HELPERS ----------

def file_hash(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def get_channel_name(filename):
    ext = filename.lower().split(".")[-1]

    if ext in ["jpg", "jpeg", "png", "gif", "webp"]:
        return "images"
    elif ext in ["pdf", "doc", "docx", "txt", "ppt", "pptx", "xls", "xlsx"]:
        return "documents"
    elif ext in ["zip", "rar", "7z", "tar", "gz"]:
        return "archives"
    else:
        return "others"


# ---------- BOT LOGIC ----------

@bot.event
async def on_ready():
    print(f"🤖 Logged in as {bot.user}")
    init_db()

    if not os.path.exists(UPLOAD_DIR):
        print("Upload directory not found.")
        await bot.close()
        return

    files = sorted(os.listdir(UPLOAD_DIR))
    if not files:
        print("No files to upload.")
        await bot.close()
        return

    for file_name in files:
        file_path = os.path.join(UPLOAD_DIR, file_name)

        if not os.path.isfile(file_path):
            continue

        if os.path.getsize(file_path) > MAX_FILE_SIZE:
            print(f"⏭️ Skipping {file_name}: larger than 25MB")
            continue

        file_hash_value = file_hash(file_path)
        if is_already_uploaded(file_hash_value):
            print(f"⏭️ Skipping {file_name}: already uploaded")
            continue

        channel_name = get_channel_name(file_name)
        channel = discord.utils.get(bot.get_all_channels(), name=channel_name)

        if not channel:
            print(f"❌ Channel #{channel_name} not found. Skipping {file_name}")
            continue

        print(f"⬆️ Uploading {file_name} → #{channel_name}")
        message = await channel.send(file=discord.File(file_path))

        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO files (filename, hash, channel, discord_url, uploaded_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                file_name,
                file_hash_value,
                channel_name,
                message.jump_url,
                datetime.utcnow().isoformat()
            )
        )
        conn.commit()
        conn.close()

        delay = random.randint(MIN_DELAY, MAX_DELAY)
        print(f"⏳ Waiting {delay}s before next upload...")
        time.sleep(delay)

    print("✅ All uploads complete")
    await bot.close()


# ---------- START ----------

bot.run(TOKEN)
