# Snapchat Web Automation

A Python-based automation script for Snapchat web version that provides automated bot-based outreach with intelligent auto-replies.

## Features

- 🤖 **Automated Chat Monitoring**: Continuously monitors for new incoming chats
- 💬 **Smart Auto-Replies**: Sends contextual responses with random delays to appear human
- ⚙️ **Configurable Settings**: Easy customization of replies, timing, and behavior
- 📝 **Comprehensive Logging**: Detailed logs for monitoring and debugging
- 🔒 **Anti-Detection**: Built-in measures to avoid bot detection
- 🎯 **Custom Reply Triggers**: Set specific responses for certain keywords

## Prerequisites

- Python 3.7 or higher
- Google Chrome browser installed
- Snapchat account
- Stable internet connection

## Installation

1. **Clone or download this repository**

   ```bash
   git clone <repository-url>
   cd snapchat-automation
   ```

2. **Install required dependencies**

   ```bash
   pip install -r requirements.txt
   ```

3. **Verify Chrome installation**
   - Make sure Google Chrome is installed on your system
   - The script will automatically download the appropriate ChromeDriver

## Configuration

### Automatic Login Setup

The script now supports automatic login! You can set up your credentials in several ways:

#### Option 1: Environment Variables (Recommended)
1. Create a `.env` file in the project directory
2. Add your credentials:
   ```
   SNAPCHAT_USERNAME=your_username_here
   SNAPCHAT_PASSWORD=your_password_here
   ```
3. The script will automatically load these credentials

#### Option 2: Config File
Edit `config.py` and add your credentials:
```python
SNAPCHAT_USERNAME = "your_username_here"
SNAPCHAT_PASSWORD = "your_password_here"
```

#### Option 3: Manual Login (Fallback)
If no credentials are provided, the script will fall back to manual login

### Other Settings

Edit `config.py` to customize your automation settings:

```python
# Automation duration and frequency
AUTOMATION_DURATION_MINUTES = 120  # Run for 2 hours
CHECK_INTERVAL_SECONDS = 30        # Check every 30 seconds

# Custom replies for specific keywords
CUSTOM_REPLIES = {
    "hello": "Hi there! Thanks for reaching out! 👋",
    "help": "I'm here to help! What do you need? 🤔"
}
```

## Usage

### Basic Usage

1. **Run the automation script**

   ```bash
   python snapchat_automation.py
   ```

2. **Manual Login**
   - The script will open Chrome and navigate to Snapchat web
   - **Manually log in** to your Snapchat account
   - The script will wait for you to complete the login process

3. **Automation Begins**
   - Once logged in, the script automatically monitors for new chats
   - Sends auto-replies to unread messages
   - Continues running for the configured duration

### Advanced Usage

```python
from snapchat_automation import SnapchatAutomation

# Create automation instance
bot = SnapchatAutomation(headless=False)

# Setup and login
bot.setup_driver()
bot.login_to_snapchat()

# Add custom replies
bot.add_custom_reply("urgent", "I'll get back to you ASAP! 🚀")

# Run automation
bot.run_automation_loop(duration_minutes=60, check_interval=15)

# Cleanup
bot.cleanup()
```

## Safety Features

- **Random Delays**: Simulates human response times (2-8 seconds)
- **Anti-Detection**: Hides automation indicators from Snapchat
- **Error Handling**: Gracefully handles network issues and errors
- **Logging**: Tracks all activities for monitoring

## Important Notes

⚠️ **Use Responsibly**

- This tool is for educational and legitimate business purposes
- Respect Snapchat's terms of service
- Don't spam or send inappropriate messages
- Use reasonable reply frequencies

⚠️ **Manual Login Required**

- The script cannot automatically log in due to security measures
- You must manually complete the login process each time
- Consider using a dedicated account for automation

## Troubleshooting

### Common Issues

1. **ChromeDriver not found**
   - The script automatically downloads ChromeDriver
   - Ensure you have a stable internet connection

2. **Login detection issues**
   - Make sure you're fully logged in before the script continues
   - Check that the chat interface is visible

3. **Element not found errors**
   - Snapchat may update their web interface
   - Check the logs for specific error messages
   - Update selectors if needed

### Debug Mode

Enable debug logging by modifying `config.py`:

```python
LOG_LEVEL = "DEBUG"
```

## File Structure

```
snapchat-automation/
├── snapchat_automation.py    # Main automation script
├── config.py                 # Configuration file
├── requirements.txt          # Python dependencies
├── README.md                 # This file
└── snapchat_automation.log   # Generated log file
```

## Customization

### Adding New Auto-Replies

```python
# In config.py
DEFAULT_REPLIES = [
    "Your custom message here! 🎉",
    "Another custom reply ✨"
]
```

### Custom Reply Triggers

```python
# In config.py
CUSTOM_REPLIES = {
    "keyword": "Your specific response",
    "question": "Answer to questions"
}
```

### Timing Adjustments

```python
# In config.py
AUTO_REPLY_DELAY_MIN = 3    # Minimum 3 seconds
AUTO_REPLY_DELAY_MAX = 10   # Maximum 10 seconds
```

## Legal Disclaimer

This tool is provided for educational purposes only. Users are responsible for:

- Complying with Snapchat's Terms of Service
- Following applicable laws and regulations
- Using the tool responsibly and ethically
- Not engaging in spam or harassment

## Support

For issues or questions:

1. Check the logs in `snapchat_automation.log`
2. Review the troubleshooting section
3. Ensure all dependencies are properly installed
4. Verify Chrome browser compatibility

## License

This project is for educational purposes. Use responsibly and in accordance with all applicable terms of service and laws.
