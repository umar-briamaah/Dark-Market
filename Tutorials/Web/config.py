#!/usr/bin/env python3
"""
Configuration file for SMS Scraper
"""

# SMS Receiving Sites Configuration
SMS_SITES = {
    'receive-sms-online': {
        'base_url': 'https://www.receive-sms-online.com',
        'enabled': True,
        'rate_limit': 2,  # seconds between requests
        'countries': ['1', '44', '33', '49', '81', '86']  # US, UK, France, Germany, Japan, China
    },
    'sms-online': {
        'base_url': 'https://sms-online.co',
        'enabled': True,
        'rate_limit': 3,
        'countries': ['1', '44', '33']
    },
    'receive-sms': {
        'base_url': 'https://receive-sms.com',
        'enabled': False,  # Disabled by default
        'rate_limit': 5,
        'countries': ['1', '44']
    }
}

# Scraping Configuration
SCRAPING_CONFIG = {
    'timeout': 15,  # seconds
    'max_retries': 3,
    'user_agent_rotation': True,
    'respect_robots_txt': True,
    'delay_between_requests': 1,  # seconds
}

# Output Configuration
OUTPUT_CONFIG = {
    'save_format': 'json',  # json, csv, txt
    'auto_save': True,
    'save_directory': './scraped_messages',
    'log_level': 'INFO',  # DEBUG, INFO, WARNING, ERROR
    'log_file': 'sms_scraper.log'
}

# Monitoring Configuration
MONITORING_CONFIG = {
    'enabled': True,
    'check_interval': 60,  # seconds
    'max_messages_in_memory': 1000,
    'notify_on_new_message': False,
    'auto_cleanup_old_messages': True
}

# Proxy Configuration (optional)
PROXY_CONFIG = {
    'enabled': False,
    'proxies': {
        'http': 'http://proxy:port',
        'https': 'https://proxy:port'
    },
    'rotate_proxies': False
}

# Country Codes Mapping
COUNTRY_CODES = {
    '1': 'United States',
    '44': 'United Kingdom',
    '33': 'France',
    '49': 'Germany',
    '81': 'Japan',
    '86': 'China',
    '91': 'India',
    '61': 'Australia',
    '7': 'Russia',
    '55': 'Brazil'
}

# Message Filtering
MESSAGE_FILTERS = {
    'min_length': 5,  # minimum message length
    'max_length': 1000,  # maximum message length
    'exclude_patterns': [
        r'spam',
        r'ads?',
        r'click here',
        r'buy now'
    ],
    'include_patterns': [],  # empty means include all
    'exclude_senders': [
        'SPAM',
        'ADS',
        'SYSTEM'
    ]
}
