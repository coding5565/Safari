import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_IDS = [int(os.getenv("ADMIN_ID", "0")), 705988948]
REQUIRED_CHANNELS = ["@sanjarbek_tojaliyev_edu"]
DB_PATH = "olimpiada.db"

AVAILABLE_SUBJECTS = [
    "📐 Matematika", "🇬🇧 Ingliz tili", "🔬 Fizika",
    "⚗️ Kimyo", "🧬 Biologiya", "💻 Informatika",
    "📖 O'zbek tili", "🌍 Geografiya", "📜 Tarix"
]

AVAILABLE_CATEGORIES = [
    "1-4 sinf", "5-7 sinf", "8-9 sinf", "10-11 sinf"
]
