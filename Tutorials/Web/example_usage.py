#!/usr/bin/env python3
"""
Example usage of the SMS Scraper
"""

from sms_scraper import SMSScraper
from advanced_sms_scraper import AdvancedSMSScraper
import time

def basic_example():
    """Basic usage example"""
    print("=== Basic SMS Scraper Example ===")
    
    # Create scraper instance
    scraper = SMSScraper()
    
    # Scrape messages from US
    print("Scraping messages from US (country code 1)...")
    messages = scraper.scrape_messages("1")
    
    print(f"Found {len(messages)} messages")
    
    # Display first few messages
    for i, msg in enumerate(messages[:3], 1):
        print(f"\n--- Message {i} ---")
        print(f"From: {msg.get('sender', 'Unknown')}")
        print(f"Content: {msg.get('content', 'No content')[:100]}...")
        print(f"Time: {msg.get('timestamp', 'Unknown')}")
    
    # Save messages
    if messages:
        scraper.save_messages(messages)
        print(f"\nSaved {len(messages)} messages to file")

def advanced_example():
    """Advanced usage example"""
    print("\n=== Advanced SMS Scraper Example ===")
    
    # Create advanced scraper
    scraper = AdvancedSMSScraper()
    
    # Scrape from specific site
    print("Scraping from receive-sms-online.com...")
    messages = scraper.scrape_site("https://www.receive-sms-online.com", "1")
    
    print(f"Found {len(messages)} messages")
    
    # Display messages with site information
    for i, msg in enumerate(messages[:3], 1):
        print(f"\n--- Message {i} ---")
        print(f"From: {msg.sender}")
        print(f"Content: {msg.content[:100]}...")
        print(f"Time: {msg.timestamp}")
        print(f"Site: {msg.site}")
        print(f"Country: {msg.country}")
    
    # Save messages
    if messages:
        scraper.save_messages(messages)
        print(f"\nSaved {len(messages)} messages to file")

def multi_country_example():
    """Example of scraping from multiple countries"""
    print("\n=== Multi-Country Scraping Example ===")
    
    scraper = SMSScraper()
    countries = ["1", "44", "33"]  # US, UK, France
    
    all_messages = []
    
    for country in countries:
        print(f"Scraping from country {country}...")
        messages = scraper.scrape_messages(country)
        print(f"Found {len(messages)} messages from country {country}")
        
        all_messages.extend(messages)
        
        # Be respectful - wait between requests
        time.sleep(2)
    
    print(f"\nTotal messages collected: {len(all_messages)}")
    
    # Save all messages
    if all_messages:
        scraper.save_messages(all_messages, "multi_country_messages.json")
        print("Saved all messages to multi_country_messages.json")

def monitoring_example():
    """Example of continuous monitoring"""
    print("\n=== Monitoring Example ===")
    print("This will monitor for new messages every 30 seconds...")
    print("Press Ctrl+C to stop")
    
    scraper = AdvancedSMSScraper()
    
    try:
        # Start monitoring (check every 30 seconds)
        scraper.monitor_site(
            "https://www.receive-sms-online.com", 
            "1", 
            interval=30
        )
    except KeyboardInterrupt:
        print("\nMonitoring stopped by user")

def main():
    """Main function to run examples"""
    print("SMS Scraper Examples")
    print("=" * 50)
    
    try:
        # Run basic example
        basic_example()
        
        # Wait a bit between examples
        time.sleep(3)
        
        # Run advanced example
        advanced_example()
        
        # Wait a bit between examples
        time.sleep(3)
        
        # Run multi-country example
        multi_country_example()
        
        # Ask if user wants to try monitoring
        print("\n" + "=" * 50)
        response = input("Would you like to try the monitoring example? (y/n): ")
        
        if response.lower() == 'y':
            monitoring_example()
        
    except Exception as e:
        print(f"Error running examples: {e}")
        print("Make sure you have installed the required dependencies:")
        print("pip install -r requirements.txt")

if __name__ == "__main__":
    main()
