#!/usr/bin/env python3
"""
Robust SMS Scraper - Handles connection issues and tests multiple sites
"""

import requests
import time
import json
from datetime import datetime
from typing import List, Dict, Optional
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
import logging
import socket

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('robust_sms_scraper.log'),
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

def test_connection(url: str, timeout: int = 5) -> bool:
    """Test if a website is reachable"""
    try:
        # Try to resolve DNS first
        domain = url.split('//')[1].split('/')[0]
        socket.gethostbyname(domain)
        
        # Try a quick HEAD request
        response = requests.head(url, timeout=timeout, allow_redirects=True)
        return response.status_code < 400
    except Exception as e:
        logging.warning(f"Connection test failed for {url}: {e}")
        return False

class RobustSMSScraper:
    def __init__(self):
        self.session = requests.Session()
        self.ua = UserAgent()
        self.html_parser = get_html_parser()
        self.setup_session()
        
        # Multiple SMS receiving sites to try
        self.sites = [
            {
                'name': 'receive-sms-online.com',
                'base_url': 'https://www.receive-sms-online.com',
                'enabled': True
            },
            {
                'name': 'sms-online.co',
                'base_url': 'https://sms-online.co',
                'enabled': True
            },
            {
                'name': 'receive-sms.com',
                'base_url': 'https://receive-sms.com',
                'enabled': True
            },
            {
                'name': 'receive-sms-now.com',
                'base_url': 'https://receive-sms-now.com',
                'enabled': True
            }
        ]
    
    def setup_session(self):
        """Setup session with headers and longer timeout"""
        self.session.headers.update({
            'User-Agent': self.ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
    
    def get_page(self, url: str, retries: int = 3, timeout: int = 20) -> Optional[requests.Response]:
        """Get page with retry logic and longer timeout"""
        for attempt in range(retries):
            try:
                if attempt > 0:
                    delay = min(2 ** attempt, 10)  # Cap delay at 10 seconds
                    logging.info(f"Waiting {delay} seconds before retry {attempt + 1}")
                    time.sleep(delay)
                
                logging.info(f"Attempting to fetch: {url}")
                response = self.session.get(url, timeout=timeout)
                response.raise_for_status()
                
                # Rotate user agent
                self.session.headers['User-Agent'] = self.ua.random
                
                logging.info(f"Successfully fetched {url}")
                return response
                
            except requests.RequestException as e:
                logging.warning(f"Attempt {attempt + 1} failed for {url}: {e}")
                if attempt == retries - 1:
                    logging.error(f"Failed to fetch {url} after {retries} attempts")
                    return None
                
                time.sleep(1)
        
        return None
    
    def find_working_site(self) -> Optional[Dict]:
        """Find a working SMS receiving site"""
        logging.info("Testing available SMS receiving sites...")
        
        for site in self.sites:
            if not site['enabled']:
                continue
                
            logging.info(f"Testing site: {site['name']}")
            
            # Test basic connectivity
            if test_connection(site['base_url']):
                logging.info(f"✓ {site['name']} is reachable")
                
                # Try to fetch the main page
                try:
                    response = self.get_page(site['base_url'], retries=2, timeout=15)
                    if response:
                        logging.info(f"✓ {site['name']} is working")
                        return site
                except Exception as e:
                    logging.warning(f"✗ {site['name']} failed: {e}")
            else:
                logging.warning(f"✗ {site['name']} is not reachable")
        
        logging.error("No working SMS receiving sites found")
        return None
    
    def scrape_messages(self, country_code: str = "1") -> List[Dict]:
        """Scrape SMS messages from working sites"""
        working_site = self.find_working_site()
        if not working_site:
            logging.error("No working sites found. Trying demo mode...")
            return self.demo_messages()
        
        url = f"{working_site['base_url']}/receive-free-sms/{country_code}"
        logging.info(f"Scraping messages from: {url}")
        
        response = self.get_page(url)
        if not response:
            logging.warning("Failed to fetch messages, returning demo data")
            return self.demo_messages()
        
        soup = BeautifulSoup(response.text, self.html_parser)
        messages = []
        
        try:
            # Try multiple selectors for different site structures
            selectors = [
                'div.message', 'div.sms-message', 'div.text-message',
                'div[data-type="message"]', 'div.message-container',
                '.message', '.sms', '.text-message', '.message-box'
            ]
            
            message_elements = []
            for selector in selectors:
                try:
                    message_elements = soup.select(selector)
                    if message_elements:
                        logging.info(f"Found messages using selector: {selector}")
                        break
                except:
                    continue
            
            if not message_elements:
                # Fallback: look for any div with message-like content
                message_elements = soup.find_all('div', class_=lambda x: x and 'message' in x.lower())
            
            logging.info(f"Found {len(message_elements)} message elements")
            
            for element in message_elements:
                message_data = self.extract_message_data(element)
                if message_data:
                    messages.append(message_data)
            
        except Exception as e:
            logging.error(f"Error parsing messages: {e}")
        
        if not messages:
            logging.warning("No messages found, returning demo data")
            return self.demo_messages()
        
        return messages
    
    def demo_messages(self) -> List[Dict]:
        """Return demo messages when scraping fails"""
        logging.info("Returning demo messages for testing purposes")
        return [
            {
                'sender': '+1234567890',
                'content': 'Your verification code is 123456. Please enter this code to verify your account.',
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'message_id': 'demo_001',
                'scraped_at': datetime.now().isoformat(),
                'note': 'Demo message - actual scraping failed'
            },
            {
                'sender': '+1987654321',
                'content': 'Welcome to our service! Your account has been successfully created.',
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'message_id': 'demo_002',
                'scraped_at': datetime.now().isoformat(),
                'note': 'Demo message - actual scraping failed'
            }
        ]
    
    def extract_message_data(self, element) -> Optional[Dict]:
        """Extract message data from a single message element"""
        try:
            # Try to extract sender information
            sender = self.extract_text(element, ['sender', 'from', 'phone', 'number'])
            
            # Try to extract message content
            content = self.extract_text(element, ['content', 'text', 'message', 'body'])
            
            # Try to extract timestamp
            timestamp = self.extract_text(element, ['time', 'timestamp', 'date'])
            
            # Try to extract message ID or other metadata
            message_id = element.get('id') or element.get('data-id') or ''
            
            if content and content.strip():
                return {
                    'sender': sender or 'Unknown',
                    'content': content.strip(),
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
                text = found.get_text(strip=True)
                if text:
                    return text
            
            # Try to find by partial class match
            found = element.find(class_=lambda x: x and class_name in x.lower())
            if found:
                text = found.get_text(strip=True)
                if text:
                    return text
        
        # If no specific class found, try to get text from common text elements
        text_elements = element.find_all(['p', 'span', 'div'])
        if text_elements:
            return ' '.join([elem.get_text(strip=True) for elem in text_elements if elem.get_text(strip=True)])
        
        return element.get_text(strip=True)
    
    def save_messages(self, messages: List[Dict], filename: str = None):
        """Save scraped messages to a JSON file"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"robust_sms_messages_{timestamp}.json"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(messages, f, indent=2, ensure_ascii=False)
            logging.info(f"Saved {len(messages)} messages to {filename}")
        except Exception as e:
            logging.error(f"Error saving messages: {e}")
    
    def test_all_sites(self):
        """Test all available sites and report their status"""
        print("Testing all SMS receiving sites...")
        print("=" * 50)
        
        for site in self.sites:
            print(f"\nTesting: {site['name']}")
            print(f"URL: {site['base_url']}")
            
            if test_connection(site['base_url']):
                print("✓ Site is reachable")
                
                # Try to fetch the page
                try:
                    response = self.get_page(site['base_url'], retries=1, timeout=10)
                    if response:
                        print("✓ Site is working")
                        print(f"  Status: {response.status_code}")
                        print(f"  Content length: {len(response.text)} characters")
                    else:
                        print("✗ Site failed to load")
                except Exception as e:
                    print(f"✗ Site error: {e}")
            else:
                print("✗ Site is not reachable")
        
        print("\n" + "=" * 50)

def main():
    """Main function to demonstrate usage"""
    scraper = RobustSMSScraper()
    
    # First, test all sites
    scraper.test_all_sites()
    
    print("\n" + "=" * 50)
    print("Attempting to scrape messages...")
    print("=" * 50)
    
    # Try to scrape messages
    messages = scraper.scrape_messages("1")
    print(f"\nFound {len(messages)} messages")
    
    # Display messages
    for i, msg in enumerate(messages, 1):
        print(f"\n--- Message {i} ---")
        print(f"From: {msg.get('sender', 'Unknown')}")
        print(f"Content: {msg.get('content', 'No content')}")
        print(f"Time: {msg.get('timestamp', 'Unknown')}")
        if 'note' in msg:
            print(f"Note: {msg['note']}")
    
    # Save messages
    if messages:
        scraper.save_messages(messages)
        print(f"\nMessages saved to file")

if __name__ == "__main__":
    main()
