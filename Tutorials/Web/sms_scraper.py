#!/usr/bin/env python3
"""
SMS Scraper - A tool to scrape SMS messages from various online SMS receiving services
"""

import requests
import time
import json
from datetime import datetime
from typing import List, Dict, Optional
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('sms_scraper.log'),
        logging.StreamHandler()
    ]
)

def get_html_parser():
    """Get the best available HTML parser"""
    try:
        import lxml
        logging.info("Using lxml parser (fast)")
        return 'lxml'
    except ImportError:
        try:
            import html5lib
            logging.info("Using html5lib parser (slower but more robust)")
            return 'html5lib'
        except ImportError:
            logging.info("Using built-in html.parser (slowest)")
            return 'html.parser'

class SMSScraper:
    def __init__(self, base_url: str = "https://www.receive-sms-online.com"):
        self.base_url = base_url
        self.session = requests.Session()
        self.ua = UserAgent()
        self.html_parser = get_html_parser()
        self.setup_session()
    
    def setup_session(self):
        """Setup session with headers and retry strategy"""
        self.session.headers.update({
            'User-Agent': self.ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
    
    def get_page(self, url: str, retries: int = 3) -> Optional[requests.Response]:
        """Get page with retry logic and rate limiting"""
        for attempt in range(retries):
            try:
                # Add delay between requests to be respectful
                if attempt > 0:
                    time.sleep(2 ** attempt)  # Exponential backoff
                
                response = self.session.get(url, timeout=10)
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
    
    def scrape_messages(self, country_code: str = "1") -> List[Dict]:
        """Scrape SMS messages from a specific country"""
        url = f"{self.base_url}/receive-free-sms/{country_code}"
        logging.info(f"Scraping messages from: {url}")
        
        response = self.get_page(url)
        if not response:
            return []
        
        soup = BeautifulSoup(response.text, self.html_parser)
        messages = []
        
        try:
            # Look for message containers - adjust selectors based on actual site structure
            message_elements = soup.find_all('div', class_='message') or \
                             soup.find_all('div', class_='sms-message') or \
                             soup.find_all('div', class_='text-message')
            
            if not message_elements:
                # Try alternative selectors
                message_elements = soup.find_all('div', {'data-type': 'message'}) or \
                                 soup.find_all('div', {'class': lambda x: x and 'message' in x.lower()})
            
            logging.info(f"Found {len(message_elements)} message elements")
            
            for element in message_elements:
                message_data = self.extract_message_data(element)
                if message_data:
                    messages.append(message_data)
            
        except Exception as e:
            logging.error(f"Error parsing messages: {e}")
        
        return messages
    
    def extract_message_data(self, element) -> Optional[Dict]:
        """Extract message data from a single message element"""
        try:
            # Try to extract sender information
            sender = self.extract_text(element, ['sender', 'from', 'phone'])
            
            # Try to extract message content
            content = self.extract_text(element, ['content', 'text', 'message', 'body'])
            
            # Try to extract timestamp
            timestamp = self.extract_text(element, ['time', 'timestamp', 'date'])
            
            # Try to extract message ID or other metadata
            message_id = element.get('id') or element.get('data-id') or ''
            
            if content:  # Only return if we have at least some content
                return {
                    'sender': sender or 'Unknown',
                    'content': content,
                    'timestamp': timestamp or 'Unknown',
                    'message_id': message_id,
                    'scraped_at': datetime.now().isoformat()
                }
        
        except Exception as e:
            logging.warning(f"Error extracting message data: {e}")
        
        return None
    
    def extract_text(self, element, possible_classes: List[str]) -> str:
        """Extract text from element using multiple possible class names"""
        for class_name in possible_classes:
            # Try to find by class
            found = element.find(class_=class_name)
            if found:
                return found.get_text(strip=True)
            
            # Try to find by partial class match
            found = element.find(class_=lambda x: x and class_name in x.lower())
            if found:
                return found.get_text(strip=True)
        
        # If no specific class found, try to get text from common text elements
        text_elements = element.find_all(['p', 'span', 'div'])
        if text_elements:
            return ' '.join([elem.get_text(strip=True) for elem in text_elements if elem.get_text(strip=True)])
        
        return element.get_text(strip=True)
    
    def save_messages(self, messages: List[Dict], filename: str = None):
        """Save scraped messages to a JSON file"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"sms_messages_{timestamp}.json"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(messages, f, indent=2, ensure_ascii=False)
            logging.info(f"Saved {len(messages)} messages to {filename}")
        except Exception as e:
            logging.error(f"Error saving messages: {e}")
    
    def get_available_countries(self) -> List[Dict]:
        """Get list of available countries for SMS receiving"""
        url = f"{self.base_url}/countries"
        logging.info(f"Getting available countries from: {url}")
        
        response = self.get_page(url)
        if not response:
            return []
        
        soup = BeautifulSoup(response.text, self.html_parser)
        countries = []
        
        try:
            # Look for country links or options
            country_elements = soup.find_all('a', href=lambda x: x and '/receive-free-sms/' in x) or \
                             soup.find_all('option', value=lambda x: x and x.isdigit())
            
            for element in country_elements:
                country_code = element.get('href', '').split('/')[-1] or element.get('value', '')
                country_name = element.get_text(strip=True)
                
                if country_code and country_name:
                    countries.append({
                        'code': country_code,
                        'name': country_name,
                        'url': f"{self.base_url}/receive-free-sms/{country_code}"
                    })
        
        except Exception as e:
            logging.error(f"Error parsing countries: {e}")
        
        return countries

def main():
    """Main function to demonstrate usage"""
    scraper = SMSScraper()
    
    # Get available countries
    print("Getting available countries...")
    countries = scraper.get_available_countries()
    print(f"Found {len(countries)} countries")
    
    # Scrape messages from US (country code 1)
    print("\nScraping messages from US...")
    messages = scraper.scrape_messages("1")
    print(f"Found {len(messages)} messages")
    
    # Display messages
    for i, msg in enumerate(messages, 1):
        print(f"\n--- Message {i} ---")
        print(f"From: {msg.get('sender', 'Unknown')}")
        print(f"Content: {msg.get('content', 'No content')}")
        print(f"Time: {msg.get('timestamp', 'Unknown')}")
    
    # Save messages to file
    if messages:
        scraper.save_messages(messages)
        print(f"\nMessages saved to file")
    
    # Try other countries if available
    if countries:
        print(f"\nTrying to scrape from first available country: {countries[0]['name']}")
        other_messages = scraper.scrape_messages(countries[0]['code'])
        print(f"Found {len(other_messages)} messages from {countries[0]['name']}")

if __name__ == "__main__":
    main()
