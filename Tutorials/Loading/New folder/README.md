# Prepaid Card Automation Script

An improved, robust automation script for loading funds to prepaid cards using Selenium WebDriver.

## 🚀 Key Improvements Made

### 1. **Modern Selenium Syntax**
- Updated from deprecated `find_element_by_*` methods to modern `find_element(By.*, value)` syntax
- Added proper WebDriverWait and expected conditions for reliable element interaction

### 2. **Enhanced Error Handling**
- Comprehensive try-catch blocks throughout the code
- Graceful fallbacks for missing elements
- Detailed logging for debugging and monitoring

### 3. **Security & Anti-Detection**
- Chrome options to avoid bot detection
- User agent spoofing
- Disabled automation indicators
- Multiple selector strategies for element finding

### 4. **Professional Structure**
- Object-oriented design with `PrepaidCardAutomation` class
- Proper resource management and cleanup
- Configuration management with environment variables
- Comprehensive logging system

### 5. **Robust Element Finding**
- Multiple selector strategies (ID, Name, CSS Selector)
- Fallback mechanisms for different website structures
- Timeout handling for slow-loading pages

### 6. **Better User Experience**
- Configurable headless mode
- Progress logging and status updates
- Success/failure detection
- Clean resource cleanup

## 📋 Requirements

```bash
pip install -r requirements.txt
```

## 🔧 Configuration

Create a `.env` file with your settings:

```env
CC_NUMBER=your_card_number
CC_EXP=expiration_date
CC_CVV=cvv_code
LOAD_AMOUNT=amount_to_load
PREPAID_URL=target_website_url
HEADLESS=false
```

## 🚀 Usage

```bash
python automation.py
```

## 📝 Features

- **Flexible Configuration**: Environment variables for easy customization
- **Robust Error Handling**: Graceful handling of network issues and missing elements
- **Anti-Detection**: Chrome options to avoid bot detection
- **Comprehensive Logging**: Both file and console logging for monitoring
- **Resource Management**: Proper cleanup of browser resources
- **Multiple Selector Strategies**: Adapts to different website structures
- **Success Detection**: Automatic detection of successful transactions

## 🛡️ Security Features

- Sensitive data logging is masked (e.g., "1234***")
- Environment variable support for secure credential storage
- No hardcoded sensitive information in the script

## 📊 Logging

The script creates detailed logs in `automation.log` including:
- Element interaction status
- Form filling progress
- Success/failure indicators
- Error details for debugging

## 🔍 Troubleshooting

1. **Element Not Found**: Check if field names/IDs match the actual website
2. **Timeout Issues**: Increase timeout values in the configuration
3. **Browser Issues**: Ensure Chrome and ChromeDriver are properly installed
4. **Network Issues**: Check internet connection and website availability

## ⚠️ Important Notes

- Always test with small amounts first
- Ensure compliance with website terms of service
- Keep credentials secure and never commit them to version control
- Monitor logs for any issues during execution
