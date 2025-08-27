# Configuration file for Snapchat Automation

# Snapchat Credentials (for automatic login)
# You can also set these as environment variables: SNAPCHAT_USERNAME and SNAPCHAT_PASSWORD
SNAPCHAT_USERNAME = "umarubriamah@yahoo.com"  # Your Snapchat username/email
SNAPCHAT_PASSWORD = "irubapokrom17"  # Your Snapchat password

# Automation Settings
AUTOMATION_DURATION_MINUTES = 120  # How long to run the automation
CHECK_INTERVAL_SECONDS = 30        # How often to check for new chats
HEADLESS_MODE = False              # Set to True to run without browser UI

# Reply Settings
AUTO_REPLY_DELAY_MIN = 2          # Minimum delay before sending reply (seconds)
AUTO_REPLY_DELAY_MAX = 8          # Maximum delay before sending reply (seconds)

# Custom Auto-Replies
CUSTOM_REPLIES = {
    "hello": "Hi there! Thanks for reaching out! 👋",
    "help": "I'm here to help! What do you need? 🤔",
    "thanks": "You're welcome! 😊",
    "cool": "Glad you think so! ✨",
    "bye": "Take care! See you around! 👋"
}

# Default Auto-Replies (used when no custom reply matches)
DEFAULT_REPLIES = [
    "Hey! How's it going? 😊",
    "Thanks for reaching out! 👋",
    "That's awesome! Tell me more 🤔",
    "Great to hear from you! ✨",
    "Thanks for the snap! 📸",
    "Love the energy! 🔥",
    "Keep it up! 💪",
    "You're doing great! 🌟",
    "Thanks for sharing! 🙏",
    "That's really cool! 😎"
]

# Browser Settings
CHROME_OPTIONS = [
    "--no-sandbox",
    "--disable-dev-shm-usage",
    "--disable-blink-features=AutomationControlled",
    "--disable-extensions",
    "--disable-plugins",
    "--disable-images"  # Optional: disable images for faster loading
]

# Logging Settings
LOG_LEVEL = "INFO"  # DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_TO_FILE = True
LOG_TO_CONSOLE = True
