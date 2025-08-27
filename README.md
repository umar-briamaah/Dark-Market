# 🚨 Threat Intelligence System

A comprehensive Python-based system for monitoring data leaks, security threats, and ransomware incidents from various dark web sources.

## ✨ Features

- **Real-time Monitoring**: Continuously monitors multiple threat intelligence sources
- **Automated Detection**: Automatically detects and classifies security threats
- **Smart Alerting**: Configurable alert system with multiple notification channels
- **Web Dashboard**: Modern, responsive web interface for threat analysis
- **REST API**: Full-featured API for integration with other systems
- **Data Analysis**: Comprehensive threat analysis and reporting
- **Multi-source Support**: Monitors various dark web forums and threat feeds

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Web Dashboard │    │   REST API      │    │   Alert System  │
│   (Frontend)    │◄──►│   (FastAPI)     │◄──►│   (Telegram/    │
└─────────────────┘    └─────────────────┘    │    Webhook)     │
                                              └─────────────────┘
         ▲                       ▲                       ▲
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌─────────────────┐
                    │   Core Monitor  │
                    │   (Scraping &   │
                    │    Analysis)    │
                    └─────────────────┘
                                 │
                    ┌─────────────────┐
                    │   Database      │
                    │   (SQLite)      │
                    └─────────────────┘
```

## 🚀 Quick Start

### 1. Installation

```bash
# Clone the repository
git clone <repository-url>
cd Dark_Market

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

Create a `.env` file in the project root:

```env
# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=False

# Telegram Bot (Optional)
TELEGRAM_BOT_TOKEN=your_bot_token_here
TELEGRAM_CHAT_ID=your_chat_id_here

# Webhook (Optional)
WEBHOOK_URL=https://your-webhook-url.com/endpoint

# Database
DATABASE_URL=sqlite:///./threat_intel.db

# Redis (Optional)
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
```

### 3. Run the System

```bash
# Run the full system (monitoring + API + dashboard)
python main.py

# Run only monitoring
python main.py --monitor-only

# Run only API server
python main.py --api-only

# Show system information
python main.py --info

# Test alert system
python main.py --test-alerts

# Run scheduled monitoring
python main.py --schedule
```

### 4. Access the Dashboard

Open your browser and navigate to: `http://localhost:8000`

## 📊 Dashboard Features

- **Real-time Statistics**: Live threat counts and alert status
- **Interactive Charts**: Visual representation of threat data
- **Threat Management**: View and manage detected threats
- **Alert System**: Monitor and manage security alerts
- **Analysis Tools**: Comprehensive threat analysis and reporting

## 🔧 Configuration Options

### Monitoring Sources

The system monitors these sources by default:
- `https://htdark.com/index.php`
- `https://darkforums.st`
- `https://ransomware.live`
- `https://breachforums.net`

### Threat Categories

- **Data Leak**: Database breaches, stolen information
- **Ransomware**: Ransomware attacks and victim data
- **Credentials**: Stolen login credentials
- **Malware**: Malicious software and tools

### Alert Thresholds

- **Views**: Alert when threat has >50 views
- **Size**: Alert when data leak >1GB
- **Severity**: Always alert on CRITICAL and HIGH threats

## 📡 API Endpoints

### Core Endpoints

- `GET /api/health` - System health check
- `GET /api/stats` - System statistics
- `GET /api/sources` - Monitoring sources and configuration

### Threat Management

- `GET /api/threats` - List threats with filtering
- `GET /api/threats/{id}` - Get specific threat
- `GET /api/threats/analysis/summary` - Threat analysis summary

### Alert Management

- `GET /api/alerts` - List alerts with filtering
- `GET /api/alerts/{id}` - Get specific alert
- `POST /api/alerts/{id}/resend` - Resend failed alert

## 🔔 Alert System

### Notification Channels

1. **Console**: Real-time alerts in terminal
2. **Telegram**: Push notifications via Telegram bot
3. **Webhook**: HTTP POST to configured endpoint
4. **Email**: SMTP-based email notifications (configurable)

### Alert Types

- **Threat Detected**: New security threat identified
- **High Severity**: Critical or high-severity threats
- **Large Data Leak**: Significant data breaches
- **High Visibility**: Threats with many views

## 🛡️ Security Considerations

- **Rate Limiting**: Built-in rate limiting to avoid detection
- **User Agents**: Rotating user agents for web scraping
- **Proxy Support**: Configurable proxy support for anonymity
- **Data Encryption**: Sensitive data encryption at rest
- **Access Control**: API authentication and authorization

## 📈 Monitoring and Analysis

### Real-time Metrics

- Total threats detected
- Threats by type and severity
- Alert status and delivery
- Source reliability metrics
- Trend analysis

### Historical Data

- 30-day threat trends
- Source performance analysis
- Threat pattern recognition
- Alert effectiveness metrics

## 🔍 Customization

### Adding New Sources

1. Add URL to `Config.MONITORING_SOURCES`
2. Customize parsing logic in `monitor.py`
3. Update threat classification rules

### Custom Alert Rules

1. Modify `AlertManager.should_alert()`
2. Add new notification channels
3. Customize alert thresholds

### Threat Classification

1. Update `THREAT_CATEGORIES` in `config.py`
2. Modify classification logic in `monitor.py`
3. Add new threat types and keywords

## 🚨 Use Cases

### Security Teams

- Monitor for company mentions in data leaks
- Track emerging threat trends
- Receive real-time security alerts
- Analyze threat intelligence data

### Researchers

- Study cybercrime patterns
- Analyze dark web activities
- Research threat actor behavior
- Academic cybersecurity research

### Organizations

- Proactive threat monitoring
- Compliance and risk assessment
- Incident response preparation
- Security awareness training

## 📋 Requirements

- Python 3.8+
- SQLite database
- Internet connection for monitoring
- Optional: Redis for caching
- Optional: Telegram bot token

## 🐛 Troubleshooting

### Common Issues

1. **Import Errors**: Ensure all dependencies are installed
2. **Database Errors**: Check database permissions and path
3. **Network Issues**: Verify internet connectivity and proxy settings
4. **Alert Failures**: Check Telegram bot configuration

### Debug Mode

Enable debug mode in `.env`:
```env
DEBUG=True
```

### Logs

Check log files for detailed error information:
```bash
tail -f threat_intel.log
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is for educational and research purposes. Use responsibly and in accordance with applicable laws and regulations.

## ⚠️ Disclaimer

This tool is designed for legitimate security research and threat intelligence purposes. Users are responsible for ensuring compliance with all applicable laws and regulations. The authors are not responsible for any misuse of this software.

## 🆘 Support

For issues and questions:
- Check the troubleshooting section
- Review the configuration options
- Examine the log files
- Create an issue in the repository

---

**🚨 Remember: This system monitors real threats. Use responsibly and ethically.**
