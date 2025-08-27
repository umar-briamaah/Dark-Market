#!/usr/bin/env python3
"""
Advanced SMS Scraper - Multi-site SMS scraping with configurable parsers
"""

import requests
import time
import json
import re
from datetime import datetime
from typing import List, Dict, Optional, Any
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
import logging
from dataclasses import dataclass
from abc import ABC, abstractmethod

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('advanced_sms_scraper.log'),
        logging.StreamHandler()
    ]
)

@dataclass
class SMSMessage:
    """Data class for SMS messages"""
    sender: str
    content: str
    timestamp: str
    message_id: str = ""
    site: str = ""
    country: str = ""
    scraped_at: str = ""

class BaseSiteParser(ABC):
    """Abstract base class for site-specific parsers"""
    
    @abstractmethod
    def parse_messages(self, soup: BeautifulSoup) -> List[SMSMessage]:
        """Parse messages from BeautifulSoup object"""
        pass
    
    @abstractmethod
    def get_countries(self, soup: BeautifulSoup) -> List[Dict[str, str]]:
        """Get available countries from the site"""
        pass

class ReceiveSMSParser(BaseSiteParser):
    """Parser for receive-sms-online.com"""
    
    def parse_messages(self, soup: BeautifulSoup) -> List[SMSMessage]:
        messages = []
        
        # Try multiple selectors for message containers
        selectors = [
            'div.message',
            'div.sms-message',
            'div.text-message',
            'div[data-type="message"]',
            'div.message-container'
        ]
        
        message_elements = []
        for selector in selectors:
            message_elements = soup.select(selector)
            if message_elements:
                break
        
        if not message_elements:
            # Fallback: look for any div with message-like content
            message_elements = soup.find_all('div', class_=lambda x: x and 'message' in x.lower())
        
        for element in message_elements:
            try:
                # Extract sender (phone number)
                sender = self._extract_sender(element)
                
                # Extract message content
                content = self._extract_content(element)
                
                # Extract timestamp
                timestamp = self._extract_timestamp(element)
                
                # Extract message ID
                message_id = element.get('id', '') or element.get('data-id', '')
                
                if content and content.strip():
                    message = SMSMessage(
                        sender=sender or "Unknown",
                        content=content.strip(),
                        timestamp=timestamp or "Unknown",
                        message_id=message_id,
                        site="receive-sms-online.com"
                    )
                    messages.append(message)
            
            except Exception as e:
                logging.warning(f"Error parsing message element: {e}")
        
        return messages
    
    def get_countries(self, soup: BeautifulSoup) -> List[Dict[str, str]]:
        countries = []
        
        # Look for country links
        country_links = soup.find_all('a', href=re.compile(r'/receive-free-sms/\d+'))
        
        for link in country_links:
            href = link.get('href', '')
            country_code = href.split('/')[-1]
            country_name = link.get_text(strip=True)
            
            if country_code and country_name:
                countries.append({
                    'code': country_code,
                    'name': country_name,
                    'url': f"https://www.receive-sms-online.com{href}"
                })
        
        return countries
    
    def _extract_sender(self, element) -> str:
        """Extract sender phone number"""
        sender_selectors = [
            '.sender', '.from', '.phone', '.number',
            '[class*="sender"]', '[class*="phone"]'
        ]
        
        for selector in sender_selectors:
            found = element.select_one(selector)
            if found:
                text = found.get_text(strip=True)
                if text:
                    return text
        
        # Try to find phone number pattern in the entire element
        phone_pattern = r'\+?[\d\s\-\(\)]+'
        text = element.get_text()
        phone_match = re.search(phone_pattern, text)
        if phone_match:
            return phone_match.group().strip()
        
        return "Unknown"
    
    def _extract_content(self, element) -> str:
        """Extract message content"""
        content_selectors = [
            '.content', '.text', '.message', '.body',
            '[class*="content"]', '[class*="text"]'
        ]
        
        for selector in content_selectors:
            found = element.select_one(selector)
            if found:
                text = found.get_text(strip=True)
                if text:
                    return text
        
        # If no specific content class found, get all text excluding sender/timestamp
        text = element.get_text(strip=True)
        
        # Remove common non-content patterns
        text = re.sub(r'\+?[\d\s\-\(\)]+', '', text)  # Remove phone numbers
        text = re.sub(r'\d{1,2}:\d{2}', '', text)     # Remove time patterns
        text = re.sub(r'\d{1,2}/\d{1,2}/\d{4}', '', text)  # Remove date patterns
        
        return text.strip()
    
    def _extract_timestamp(self, element) -> str:
        """Extract timestamp"""
        time_selectors = [
            '.time', '.timestamp', '.date',
            '[class*="time"]', '[class*="date"]'
        ]
        
        for selector in time_selectors:
            found = element.select_one(selector)
            if found:
                text = found.get_text(strip=True)
                if text:
                    return text
        
        # Look for time patterns in the entire element
        time_patterns = [
            r'\d{1,2}:\d{2}(?::\d{2})?',  # HH:MM or HH:MM:SS
            r'\d{1,2}/\d{1,2}/\d{4}',      # MM/DD/YYYY
            r'\d{4}-\d{2}-\d{2}'           # YYYY-MM-DD
        ]
        
        text = element.get_text()
        for pattern in time_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group()
        
        return "Unknown"

class SMSOnlineParser(BaseSiteParser):
    """Parser for sms-online.co"""
    
    def parse_messages(self, soup: BeautifulSoup) -> List[SMSMessage]:
        messages = []
        
        # Look for message containers
        message_elements = soup.select('.message, .sms, .text-message')
        
        for element in message_elements:
            try:
                sender = self._extract_sender(element)
                content = self._extract_content(element)
                timestamp = self._extract_timestamp(element)
                message_id = element.get('id', '')
                
                if content and content.strip():
                    message = SMSMessage(
                        sender=sender or "Unknown",
                        content=content.strip(),
                        timestamp=timestamp or "Unknown",
                        message_id=message_id,
                        site="sms-online.co"
                    )
                    messages.append(message)
            
            except Exception as e:
                logging.warning(f"Error parsing message element: {e}")
        
        return messages
    
    def get_countries(self, soup: BeautifulSoup) -> List[Dict[str, str]]:
        # Implementation for sms-online.co
        return []

class AdvancedSMSScraper:
    """Advanced SMS scraper supporting multiple sites"""
    
    def __init__(self):
        self.session = requests.Session()
        self.ua = UserAgent()
        self.parsers = {
            'receive-sms-online.com': ReceiveSMSParser(),
            'sms-online.co': SMSOnlineParser()
        }
        self.setup_session()
    
    def setup_session(self):
        """Setup session with headers"""
        self.session.headers.update({
            'User-Agent': self.ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
    
    def get_page(self, url: str, retries: int = 3) -> Optional[requests.Response]:
        """Get page with retry logic"""
        for attempt in range(retries):
            try:
                if attempt > 0:
                    time.sleep(2 ** attempt)
                
                response = self.session.get(url, timeout=15)
                response.raise_for_status()
                
                # Rotate user agent
                self.session.headers['User-Agent'] = self.ua.random
                
                return response
                
            except requests.RequestException as e:
                logging.warning(f"Attempt {attempt + 1} failed for {url}: {e}")
                if attempt == retries - 1:
                    logging.error(f"Failed to fetch {url} after {retries} attempts")
                    return None
                
                time.sleep(1)
        
        return None
    
    def scrape_site(self, base_url: str, country_code: str = "1") -> List[SMSMessage]:
        """Scrape messages from a specific site and country"""
        domain = self._extract_domain(base_url)
        parser = self.parsers.get(domain)
        
        if not parser:
            logging.warning(f"No parser available for domain: {domain}")
            return []
        
        url = f"{base_url}/receive-free-sms/{country_code}"
        logging.info(f"Scraping from: {url}")
        
        response = self.get_page(url)
        if not response:
            return []
        
        soup = BeautifulSoup(response.text, 'html.parser')
        messages = parser.parse_messages(soup)
        
        # Add country and site information
        for message in messages:
            message.country = country_code
            message.scraped_at = datetime.now().isoformat()
        
        return messages
    
    def _extract_domain(self, url: str) -> str:
        """Extract domain from URL"""
        import urllib.parse
        parsed = urllib.parse.urlparse(url)
        return parsed.netloc
    
    def save_messages(self, messages: List[SMSMessage], filename: str = None):
        """Save messages to JSON file"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"advanced_sms_messages_{timestamp}.json"
        
        # Convert dataclass objects to dictionaries
        message_dicts = []
        for msg in messages:
            message_dicts.append({
                'sender': msg.sender,
                'content': msg.content,
                'timestamp': msg.timestamp,
                'message_id': msg.message_id,
                'site': msg.site,
                'country': msg.country,
                'scraped_at': msg.scraped_at
            })
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(message_dicts, f, indent=2, ensure_ascii=False)
            logging.info(f"Saved {len(messages)} messages to {filename}")
        except Exception as e:
            logging.error(f"Error saving messages: {e}")
    
    def monitor_site(self, base_url: str, country_code: str = "1", 
                    interval: int = 60, max_messages: int = 100):
        """Continuously monitor a site for new messages"""
        logging.info(f"Starting monitoring of {base_url} every {interval} seconds")
        
        seen_messages = set()
        
        try:
            while True:
                messages = self.scrape_site(base_url, country_code)
                
                new_messages = []
                for msg in messages:
                    # Create a unique identifier for the message
                    msg_id = f"{msg.sender}_{msg.content[:50]}_{msg.timestamp}"
                    
                    if msg_id not in seen_messages:
                        seen_messages.add(msg_id)
                        new_messages.append(msg)
                        
                        if len(seen_messages) > max_messages:
                            # Remove oldest messages to prevent memory issues
                            seen_messages.clear()
                
                if new_messages:
                    logging.info(f"Found {len(new_messages)} new messages")
                    self.save_messages(new_messages)
                    
                    for msg in new_messages:
                        print(f"\n--- New Message ---")
                        print(f"From: {msg.sender}")
                        print(f"Content: {msg.content}")
                        print(f"Time: {msg.timestamp}")
                else:
                    logging.info("No new messages found")
                
                time.sleep(interval)
                
        except KeyboardInterrupt:
            logging.info("Monitoring stopped by user")
        except Exception as e:
            logging.error(f"Error during monitoring: {e}")

def main():
    """Main function demonstrating advanced scraper usage"""
    scraper = AdvancedSMSScraper()
    
    # Scrape from receive-sms-online.com
    print("Scraping from receive-sms-online.com...")
    messages = scraper.scrape_site("https://www.receive-sms-online.com", "1")
    print(f"Found {len(messages)} messages")
    
    # Display messages
    for i, msg in enumerate(messages, 1):
        print(f"\n--- Message {i} ---")
        print(f"From: {msg.sender}")
        print(f"Content: {msg.content}")
        print(f"Time: {msg.timestamp}")
        print(f"Site: {msg.site}")
    
    # Save messages
    if messages:
        scraper.save_messages(messages)
        print(f"\nMessages saved to file")
    
    # Ask user if they want to start monitoring
    response = input("\nWould you like to start monitoring for new messages? (y/n): ")
    if response.lower() == 'y':
        scraper.monitor_site("https://www.receive-sms-online.com", "1", interval=30)

if __name__ == "__main__":
    main()
