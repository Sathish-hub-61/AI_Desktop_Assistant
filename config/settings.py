
# config/settings.py

import os
from pathlib import Path
import sqlite3
import datetime

# Weather & News API Keys
WEATHER_API_KEY = "a6428b7e9764c2fe15e0e153ba74bb68"
NEWS_API_KEY = "180e18b65a1a4fbf9665444085d15519"


BASE_DIR = Path(__file__).resolve().parents[1]

# API keys (replace the placeholders)
OPENWEATHERMAP_API_KEY = os.environ.get("OPENWEATHERMAP_API_KEY", "a6428b7e9764c2fe15e0e153ba74bb68")
NEWSAPI_API_KEY = os.environ.get("NEWSAPI_API_KEY", "180e18b65a1a4fbf9665444085d15519")

# Email (SMTP) settings
SMTP_HOST = os.environ.get("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.environ.get("SMTP_PORT", 587))
EMAIL_ADDRESS = os.environ.get("EMAIL_ADDRESS", "satishak2005@gmail.com")
EMAIL_PASSWORD = os.environ.get("EMAIL_PASSWORD", "Sathish@2005")

# Database
DB_PATH = BASE_DIR / "database" / "assistant.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

def init_db():
    """Creates history table if not present"""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT NOT NULL,
        user_text TEXT NOT NULL,
        assistant_text TEXT NOT NULL,
        intent TEXT
    );
    """)
    conn.commit()
    conn.close()

def log_history(user_text: str, assistant_text: str, intent: str = None):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO history (timestamp, user_text, assistant_text, intent) VALUES (?,?,?,?)",
        (datetime.datetime.utcnow().isoformat(), user_text, assistant_text, intent)
    )
    conn.commit()
    conn.close()

# initialize DB at import time
init_db()

