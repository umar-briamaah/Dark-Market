#!/usr/bin/env python3
"""
SMS Verification Checker - Automatically checks for verification codes
"""

import requests
import time
import json
import re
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
        logging.FileHandler('verification_checker.log'),
        logging.StreamHandler()
    ]
)

class SMSVerificationChecker:
    """Specialized checker for verification codes"""
    
    def __init__(self):
        self.session = requests.Session()
        self.ua = UserAgent()
        self.setup_session()
        self.known_messages = set()
        
        # Common verification code patterns
        self.verification_patterns = [
            r'\b\d{4,6}\b',  # 4-6 digit codes
            r'verification code[:\s]*(\d+)',
            r'code[:\s]*(\d+)',
            r'(\d{4,6})',
            r'OTP[:\s]*(\d+)',
            r'one-time[:\s]*(\d+)'
        ]
    
    def setup_session(self):
        """Setup session with headers"""
        self.session.headers.update({
            'User-Agent': self.ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        })
    
    def get_page(self, url: str, timeout: int = 15, special_headers: Dict = None) -> Optional[requests.Response]:
        """Get page with retry logic and special handling"""
        try:
            headers = self.session.headers.copy()
            if special_headers:
                headers.update(special_headers)
            
            response = self.session.get(url, timeout=timeout, headers=headers)
            return response  # Don't raise_for_status for 403 sites
        except Exception as e:
            logging.warning(f"Failed to fetch {url}: {e}")
            return None
    
    def get_special_headers(self, site_name: str) -> Dict:
        """Get special headers for sites that need them"""
        special_headers = {}
        
        if 'sms-activate' in site_name:
            # SMS Activate often needs referer and specific headers
            special_headers.update({
                'Referer': 'https://sms-activate.org/',
                'Origin': 'https://sms-activate.org',
                'Sec-Fetch-Dest': 'document',
                'Sec-Fetch-Mode': 'navigate',
                'Sec-Fetch-Site': 'same-origin',
            })
        elif '5sim' in site_name:
            # 5SIM needs specific headers
            special_headers.update({
                'Referer': 'https://5sim.net/',
                'Origin': 'https://5sim.net',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            })
        elif 'sms-receive' in site_name:
            # SMS Receive needs different approach
            special_headers.update({
                'Referer': 'https://sms-receive.net/',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            })
        
        return special_headers
    
    def check_sms_site(self, site_url: str, country_code: str = "1", site_name: str = "") -> List[Dict]:
        """Check SMS site for new messages with special handling"""
        site_name = site_name or site_url.split('//')[1].split('/')[0]
        
        # Try different URL patterns for different sites
        url_patterns = [
            f"{site_url}/receive-free-sms/{country_code}",
            f"{site_url}/receive-sms/{country_code}",
            f"{site_url}/free-sms/{country_code}",
            f"{site_url}/sms/{country_code}",
            f"{site_url}/receive/{country_code}",
            f"{site_url}/number/{country_code}",
            f"{site_url}/messages/{country_code}",
            f"{site_url}/inbox/{country_code}"
        ]
        
        # Add site-specific patterns
        if 'sms-activate' in site_name:
            url_patterns.extend([
                f"{site_url}/en/getNumber/",
                f"{site_url}/en/",
                f"{site_url}/getNumber/"
            ])
        elif '5sim' in site_name:
            url_patterns.extend([
                f"{site_url}/en/",
                f"{site_url}/free/",
                f"{site_url}/numbers/"
            ])
        elif 'sms-receive' in site_name:
            url_patterns.extend([
                f"{site_url}/free/",
                f"{site_url}/numbers/",
                f"{site_url}/receive/"
            ])
        
        for url in url_patterns:
            logging.info(f"Trying: {url}")
            special_headers = self.get_special_headers(site_name)
            response = self.get_page(url, special_headers=special_headers)
            
            if response:
                # For 403 sites, we still try to parse if we get content
                if response.status_code == 200 or (response.status_code == 403 and len(response.text) > 1000):
                    logging.info(f"Got response: {response.status_code}, size: {len(response.text)}")
                    return self.parse_messages(response.text, site_url, site_name)
        
        # If no patterns work, try the base URL with special handling
        logging.info(f"Trying base URL: {site_url}")
        special_headers = self.get_special_headers(site_name)
        response = self.get_page(site_url, special_headers=special_headers)
        
        if response and (response.status_code == 200 or (response.status_code == 403 and len(response.text) > 1000)):
            return self.parse_messages(response.text, site_url, site_name)
        
        return []
    
    def parse_messages(self, html_content: str, site_url: str, site_name: str = "") -> List[Dict]:
        """Parse messages from HTML content with site-specific handling"""
        soup = BeautifulSoup(html_content, 'html.parser')
        messages = []
        
        # Site-specific parsing strategies
        if 'sms-activate' in site_name:
            messages = self.parse_sms_activate(soup)
        elif '5sim' in site_name:
            messages = self.parse_5sim(soup)
        elif 'sms-receive' in site_name:
            messages = self.parse_sms_receive(soup)
        else:
            messages = self.parse_generic(soup)
        
        return messages
    
    def parse_sms_activate(self, soup) -> List[Dict]:
        """Parse SMS Activate specific structure"""
        messages = []
        try:
            # SMS Activate often uses specific classes
            selectors = [
                'div.phone-item', 'div.number-item', 'div.sms-item',
                'div[data-id]', 'div.phone', 'div.sms'
            ]
            
            for selector in selectors:
                elements = soup.select(selector)
                if elements:
                    logging.info(f"SMS Activate: Found {len(elements)} elements with {selector}")
                    for element in elements:
                        msg = self.extract_sms_activate_data(element)
                        if msg:
                            messages.append(msg)
                    break
        except Exception as e:
            logging.warning(f"Error parsing SMS Activate: {e}")
        
        return messages
    
    def parse_5sim(self, soup) -> List[Dict]:
        """Parse 5SIM specific structure"""
        messages = []
        try:
            # 5SIM specific selectors
            selectors = [
                'div.sms-item', 'div.message-item', 'div.msg',
                'div[data-phone]', 'div.phone', 'div.sms'
            ]
            
            for selector in selectors:
                elements = soup.select(selector)
                if elements:
                    logging.info(f"5SIM: Found {len(elements)} elements with {selector}")
                    for element in elements:
                        msg = self.extract_5sim_data(element)
                        if msg:
                            messages.append(msg)
                    break
        except Exception as e:
            logging.warning(f"Error parsing 5SIM: {e}")
        
        return messages
    
    def parse_sms_receive(self, soup) -> List[Dict]:
        """Parse SMS Receive specific structure"""
        messages = []
        try:
            # SMS Receive specific selectors
            selectors = [
                'div.sms-message', 'div.message', 'div.msg',
                'div[data-number]', 'div.number', 'div.sms'
            ]
            
            for selector in selectors:
                elements = soup.select(selector)
                if elements:
                    logging.info(f"SMS Receive: Found {len(elements)} elements with {selector}")
                    for element in elements:
                        msg = self.extract_sms_receive_data(element)
                        if msg:
                            messages.append(msg)
                    break
        except Exception as e:
            logging.warning(f"Error parsing SMS Receive: {e}")
        
        return messages
    
    def parse_generic(self, soup) -> List[Dict]:
        """Parse generic SMS site structure"""
        messages = []
        
        # Try multiple selectors for message containers
        selectors = [
            'div.message', 'div.sms-message', 'div.text-message',
            'div[data-type="message"]', '.message', '.sms',
            'div.msg', 'div.sms', 'div.text', 'div.content',
            'li.message', 'li.sms', 'tr.message', 'tr.sms'
        ]
        
        message_elements = []
        for selector in selectors:
            try:
                message_elements = soup.select(selector)
                if message_elements:
                    logging.info(f"Generic: Found {len(message_elements)} messages with selector: {selector}")
                    break
            except:
                continue
        
        if not message_elements:
            # Fallback: look for any div with message-like content
            message_elements = soup.find_all('div', class_=lambda x: x and 'message' in x.lower())
            if not message_elements:
                message_elements = soup.find_all(['div', 'li', 'tr'], class_=lambda x: x and any(word in x.lower() for word in ['sms', 'text', 'msg', 'content']))
        
        for element in message_elements:
            try:
                message_data = self.extract_message_data(element)
                if message_data:
                    messages.append(message_data)
            except Exception as e:
                logging.warning(f"Error parsing message: {e}")
        
        return messages
    
    def extract_sms_activate_data(self, element) -> Optional[Dict]:
        """Extract data from SMS Activate element"""
        try:
            # SMS Activate specific extraction
            phone = element.find(class_=lambda x: x and 'phone' in x.lower())
            sms = element.find(class_=lambda x: x and 'sms' in x.lower())
            time_elem = element.find(class_=lambda x: x and 'time' in x.lower())
            
            if phone and sms:
                return {
                    'sender': phone.get_text(strip=True) or 'Unknown',
                    'content': sms.get_text(strip=True) or 'Unknown',
                    'timestamp': time_elem.get_text(strip=True) if time_elem else 'Unknown',
                    'message_id': element.get('id') or element.get('data-id') or '',
                    'scraped_at': datetime.now().isoformat()
                }
        except Exception as e:
            logging.warning(f"Error extracting SMS Activate data: {e}")
        return None
    
    def extract_5sim_data(self, element) -> Optional[Dict]:
        """Extract data from 5SIM element"""
        try:
            # 5SIM specific extraction
            phone = element.find(class_=lambda x: x and 'phone' in x.lower())
            message = element.find(class_=lambda x: x and 'message' in x.lower())
            time_elem = element.find(class_=lambda x: x and 'time' in x.lower())
            
            if phone and message:
                return {
                    'sender': phone.get_text(strip=True) or 'Unknown',
                    'content': message.get_text(strip=True) or 'Unknown',
                    'timestamp': time_elem.get_text(strip=True) if time_elem else 'Unknown',
                    'message_id': element.get('id') or element.get('data-id') or '',
                    'scraped_at': datetime.now().isoformat()
                }
        except Exception as e:
            logging.warning(f"Error extracting 5SIM data: {e}")
        return None
    
    def extract_sms_receive_data(self, element) -> Optional[Dict]:
        """Extract data from SMS Receive element"""
        try:
            # SMS Receive specific extraction
            number = element.find(class_=lambda x: x and 'number' in x.lower())
            text = element.find(class_=lambda x: x and 'text' in x.lower())
            time_elem = element.find(class_=lambda x: x and 'time' in x.lower())
            
            if number and text:
                return {
                    'sender': number.get_text(strip=True) or 'Unknown',
                    'content': text.get_text(strip=True) or 'Unknown',
                    'timestamp': time_elem.get_text(strip=True) if time_elem else 'Unknown',
                    'message_id': element.get('id') or element.get('data-id') or '',
                    'scraped_at': datetime.now().isoformat()
                }
        except Exception as e:
            logging.warning(f"Error extracting SMS Receive data: {e}")
        return None
    
    def extract_message_data(self, element) -> Optional[Dict]:
        """Extract message data from element"""
        try:
            # Extract sender
            sender = self.extract_text(element, ['sender', 'from', 'phone', 'number'])
            
            # Extract content
            content = self.extract_text(element, ['content', 'text', 'message', 'body'])
            
            # Extract timestamp
            timestamp = self.extract_text(element, ['time', 'timestamp', 'date'])
            
            # Extract message ID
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
        """Extract text from element"""
        for class_name in possible_classes:
            found = element.find(class_=class_name)
            if found:
                text = found.get_text(strip=True)
                if text:
                    return text
        
        # Fallback: get all text
        return element.get_text(strip=True)
    
    def find_verification_codes(self, messages: List[Dict]) -> List[Dict]:
        """Find messages containing verification codes"""
        verification_messages = []
        
        for msg in messages:
            content = msg.get('content', '').lower()
            
            # Check if it's a new message
            msg_hash = f"{msg.get('sender')}_{msg.get('content')[:50]}"
            if msg_hash in self.known_messages:
                continue
            
            self.known_messages.add(msg_hash)
            
            # Look for verification code patterns
            for pattern in self.verification_patterns:
                matches = re.findall(pattern, content, re.IGNORECASE)
                if matches:
                    verification_messages.append({
                        **msg,
                        'verification_code': matches[0],
                        'pattern_matched': pattern
                    })
                    break
        
        return verification_messages
    
    def monitor_for_codes(self, site_url: str, country_code: str = "1", 
                         interval: int = 30, max_checks: int = 100, site_name: str = ""):
        """Continuously monitor for verification codes"""
        print(f"🔍 Monitoring {site_url} for verification codes...")
        print(f"⏱️  Checking every {interval} seconds")
        print(f"🛑 Press Ctrl+C to stop")
        print("=" * 60)
        
        check_count = 0
        
        try:
            while check_count < max_checks:
                check_count += 1
                print(f"\n📱 Check #{check_count} at {datetime.now().strftime('%H:%M:%S')}")
                
                # Get messages
                messages = self.check_sms_site(site_url, country_code, site_name)
                
                if messages:
                    print(f"   Found {len(messages)} messages")
                    
                    # Look for verification codes
                    verification_messages = self.find_verification_codes(messages)
                    
                    if verification_messages:
                        print(f"   🎯 Found {len(verification_messages)} verification codes!")
                        
                        for msg in verification_messages:
                            print(f"\n   📨 NEW VERIFICATION CODE:")
                            print(f"      From: {msg['sender']}")
                            print(f"      Code: {msg['verification_code']}")
                            print(f"      Content: {msg['content'][:100]}...")
                            print(f"      Time: {msg['timestamp']}")
                    else:
                        print(f"   No new verification codes found")
                else:
                    print(f"   No messages found")
                
                # Wait before next check
                print(f"   ⏳ Waiting {interval} seconds...")
                time.sleep(interval)
                
        except KeyboardInterrupt:
            print(f"\n🛑 Monitoring stopped by user")
            print(f"📊 Total checks: {check_count}")
            print(f"💾 Known messages: {len(self.known_messages)}")
    
    def save_verification_codes(self, messages: List[Dict], filename: str = None):
        """Save verification codes to file"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"verification_codes_{timestamp}.json"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(messages, f, indent=2, ensure_ascii=False)
            print(f"💾 Saved {len(messages)} verification codes to {filename}")
        except Exception as e:
            print(f"❌ Error saving: {e}")

def main():
    """Main function"""
    print("🔐 SMS Verification Code Checker")
    print("=" * 50)
    
    checker = SMSVerificationChecker()
    
    # Working SMS sites with special handling
    sites = [
        {
            'name': 'sms-online.co',
            'url': 'https://sms-online.co',
            'country': '1',  # US
            'status': '✅ Working (Status 200)',
            'type': 'standard'
        },
        {
            'name': 'receive-sms.com',
            'url': 'https://receive-sms.com',
            'country': '1',  # US
            'status': '✅ Working (Status 200)',
            'type': 'standard'
        },
        {
            'name': 'receive-sms-online.info',
            'url': 'https://receive-sms-online.info',
            'country': '1',  # US
            'status': '✅ Working (Status 200)',
            'type': 'standard'
        },
        {
            'name': 'sms-receive.net',
            'url': 'https://sms-receive.net',
            'country': '1',  # US
            'status': '🔧 Special Handling (Status 403)',
            'type': 'special'
        },
        {
            'name': 'sms-activate.org',
            'url': 'https://sms-activate.org',
            'country': '1',  # US
            'status': '🔧 Special Handling (Status 403)',
            'type': 'special'
        },
        {
            'name': '5sim.net',
            'url': 'https://5sim.net',
            'country': '1',  # US
            'status': '🔧 Special Handling (Status 403)',
            'type': 'special'
        }
    ]
    
    print("📋 Available SMS sites:")
    for i, site in enumerate(sites, 1):
        print(f"   {i}. {site['name']} - {site['status']}")
        print(f"      URL: {site['url']}")
        if site['type'] == 'special':
            print(f"      🔧 Uses special parsing and headers")
    
    print("\n💡 How to use:")
    print("   1. Go to one of these sites in your browser")
    print("   2. Get a free phone number")
    print("   3. Use that number for app verification")
    print("   4. Run this script to automatically check for SMS")
    
    print("\n🚀 Starting verification code monitoring...")
    print("💡 Using the best working site: sms-online.co")
    
    # Start monitoring the best working site
    site = sites[0]  # sms-online.co
    checker.monitor_for_codes(site['url'], site['country'], interval=30, site_name=site['name'])

if __name__ == "__main__":
    main()
