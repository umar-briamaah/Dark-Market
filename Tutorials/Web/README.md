# SMS Scraper Project

A comprehensive Python tool for scraping SMS messages from various online SMS receiving services.

## Features

- **Multi-site Support**: Works with multiple SMS receiving websites
- **Configurable Parsers**: Site-specific parsers for different website structures
- **Rate Limiting**: Respectful scraping with configurable delays
- **Error Handling**: Robust error handling with retry logic
- **Logging**: Comprehensive logging for debugging and monitoring
- **Data Export**: Save messages in JSON format
- **Continuous Monitoring**: Real-time monitoring for new messages
- **User Agent Rotation**: Prevents detection and blocking

## Installation

1. **Clone or download the project files**
2. **Install Python dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

## Quick Start

### Basic Usage

```python
from sms_scraper import SMSScraper

# Create scraper instance
scraper = SMSScraper()

# Scrape messages from US (country code 1)
messages = scraper.scrape_messages("1")

# Display messages
for msg in messages:
    print(f"From: {msg['sender']}")
    print(f"Content: {msg['content']}")
    print(f"Time: {msg['timestamp']}")
    print("---")

# Save to file
scraper.save_messages(messages)
```

### Advanced Usage

```python
from advanced_sms_scraper import AdvancedSMSScraper

# Create advanced scraper
scraper = AdvancedSMSScraper()

# Scrape from specific site
messages = scraper.scrape_site("https://www.receive-sms-online.com", "1")

# Start monitoring for new messages
scraper.monitor_site("https://www.receive-sms-online.com", "1", interval=30)
```

## Configuration

Edit `config.py` to customize:

- **SMS Sites**: Enable/disable sites and configure rate limits
- **Scraping Settings**: Timeouts, retries, delays
- **Output Options**: File format, auto-save, logging
- **Monitoring**: Check intervals, memory limits
- **Filtering**: Message length limits, spam filters

## Available Sites

### Currently Supported

- **receive-sms-online.com** - Primary SMS receiving service
- **sms-online.co** - Alternative SMS service

### Adding New Sites

1. Create a new parser class inheriting from `BaseSiteParser`
2. Implement `parse_messages()` and `get_countries()` methods
3. Add the parser to the `AdvancedSMSScraper` class

## Usage Examples

### 1. Simple One-time Scraping

```bash
python sms_scraper.py
```

### 2. Advanced Multi-site Scraping

```bash
python advanced_sms_scraper.py
```

### 3. Continuous Monitoring

```python
# Start monitoring every 30 seconds
scraper.monitor_site("https://www.receive-sms-online.com", "1", interval=30)
```

### 4. Custom Country Codes

```python
# Scrape from UK (44), France (33), Germany (49)
countries = ["44", "33", "49"]
for country in countries:
    messages = scraper.scrape_messages(country)
    print(f"Found {len(messages)} messages from country {country}")
```

## Output Format

Messages are saved in JSON format:

```json
[
  {
    "sender": "+1234567890",
    "content": "Your verification code is 123456",
    "timestamp": "2024-01-15 14:30:00",
    "message_id": "msg_001",
    "scraped_at": "2024-01-15T14:30:00.123456"
  }
]
```

## Ethical Considerations

⚠️ **Important**: This tool is for educational and legitimate testing purposes only.

- **Respect Rate Limits**: Use appropriate delays between requests
- **Check robots.txt**: Respect website crawling policies
- **Don't Overwhelm Servers**: Be mindful of server resources
- **Legal Compliance**: Ensure compliance with local laws and website terms

## Troubleshooting

### Common Issues

1. **No messages found**
   - Check if the website structure has changed
   - Verify the country code is correct
   - Check if the site is accessible

2. **Connection errors**
   - Verify internet connection
   - Check if the site is down
   - Try using a different network

3. **Parsing errors**
   - Website structure may have changed
   - Check logs for specific error messages
   - Update selectors in the parser classes

### Debug Mode

Enable debug logging in `config.py`:

```python
OUTPUT_CONFIG = {
    'log_level': 'DEBUG',
    # ... other settings
}
```

## Dependencies

- **requests**: HTTP library for making requests
- **beautifulsoup4**: HTML parsing and navigation
- **lxml**: Fast XML/HTML parser
- **fake-useragent**: User agent rotation
- **selenium**: For JavaScript-heavy sites (optional)

## Contributing

1. Fork the project
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is for educational purposes. Please use responsibly and in accordance with website terms of service.

## Disclaimer

This tool is provided as-is without any warranties. Users are responsible for ensuring their use complies with applicable laws and website terms of service.
