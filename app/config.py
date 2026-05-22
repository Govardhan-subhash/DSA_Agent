"""
Configuration settings for the DSA Daily Question Agent
"""
import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Database
DATABASE_URL = f"sqlite:///{BASE_DIR}/data/dsa_agent.db"

# Email Configuration
SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
SMTP_USER = os.getenv("SMTP_USER", "your_email@gmail.com")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "your_app_password")
FROM_EMAIL = os.getenv("FROM_EMAIL", "your_email@gmail.com")

# Scheduler Configuration
DAILY_QUESTION_TIME = "08:00"  # Time to send daily questions (24-hour format)
TIMEZONE = "Asia/Kolkata"

# Question Distribution (Weekly percentages)
DIFFICULTY_DISTRIBUTION = {
    "Easy": 0.45,      # 45%
    "Medium": 0.35,    # 35%
    "Hard": 0.20       # 20%
}

# Scraper Configuration
STRIVER_SHEET_URL = "https://takeuforward.org/strivers-a2z-dsa-course/strivers-a2z-dsa-course-sheet-2"
REQUEST_TIMEOUT = 30
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"

# Logging
LOG_FILE = BASE_DIR / "logs" / "app.log"
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# Application Settings
APP_NAME = "DSA Daily Question Agent"
APP_VERSION = "1.0.0"
DEBUG = os.getenv("DEBUG", "False").lower() == "true"
