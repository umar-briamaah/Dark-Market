import os
from dotenv import load_dotenv
from typing import List, Dict, Any

load_dotenv()

class Config:
    # Database Configuration
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./threat_intel.db")
    
    # API Configuration
    API_HOST = os.getenv("API_HOST", "0.0.0.0")
    API_PORT = int(os.getenv("API_PORT", "8000"))
    DEBUG = os.getenv("DEBUG", "False").lower() == "true"
    
    # Telegram Bot Configuration
    TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
    TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")
    
    # Monitoring Sources
    MONITORING_SOURCES = [
        "https://htdark.com/index.php",
        "https://darkforums.st",
        "https://ransomware.live",
        "https://breachforums.net"
    ]
    
    # Keywords to monitor
    MONITORING_KEYWORDS = [
        "data leak", "breach", "ransomware", "victim", "stolen",
        "credentials", "database", "logs", "personal information"
    ]
    
    # Alert Thresholds
    ALERT_THRESHOLD_VIEWS = 50
    ALERT_THRESHOLD_SIZE = "1GB"
    
    # Redis Configuration
    REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
    REDIS_DB = int(os.getenv("REDIS_DB", "0"))
    
    # Logging Configuration
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE = os.getenv("LOG_FILE", "threat_intel.log")
    
    # Webhook Configuration
    WEBHOOK_URL = os.getenv("WEBHOOK_URL", "")
    
    # Rate Limiting
    RATE_LIMIT_REQUESTS = int(os.getenv("RATE_LIMIT_REQUESTS", "100"))
    RATE_LIMIT_WINDOW = int(os.getenv("RATE_LIMIT_WINDOW", "3600"))  # 1 hour

# Threat Categories
THREAT_CATEGORIES = {
    "data_leak": {
        "keywords": ["data leak", "breach", "stolen", "database"],
        "severity": "HIGH",
        "color": "red"
    },
    "ransomware": {
        "keywords": ["ransomware", "victim", "encrypted", "demand"],
        "severity": "CRITICAL",
        "color": "purple"
    },
    "credentials": {
        "keywords": ["credentials", "passwords", "login", "auth"],
        "severity": "MEDIUM",
        "color": "orange"
    },
    "malware": {
        "keywords": ["malware", "virus", "trojan", "spyware"],
        "severity": "HIGH",
        "color": "yellow"
    }
}

# Notification Channels
NOTIFICATION_CHANNELS = {
    "telegram": True,
    "email": False,
    "webhook": False,
    "console": True
}
