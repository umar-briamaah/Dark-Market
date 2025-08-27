#!/usr/bin/env python3
"""
Test Special Handling Sites - Test sites that need custom parsing
"""

from sms_verification_checker import SMSVerificationChecker
import time

def test_special_sites():
    """Test sites that need special handling"""
    print("🔧 Testing Special Handling Sites")
    print("=" * 50)
    
    checker = SMSVerificationChecker()
    
    # Sites that need special handling
    special_sites = [
        {
            'name': 'sms-activate.org',
            'url': 'https://sms-activate.org',
            'country': '1'
        },
        {
            'name': '5sim.net',
            'url': 'https://5sim.net',
            'country': '1'
        },
        {
            'name': 'sms-receive.net',
            'url': 'https://sms-receive.net',
            'country': '1'
        }
    ]
    
    for site in special_sites:
        print(f"\n{'='*20} {site['name']} {'='*20}")
        print(f"Testing: {site['url']}")
        
        # Test the site
        messages = checker.check_sms_site(site['url'], site['country'], site['name'])
        
        if messages:
            print(f"✅ Success! Found {len(messages)} messages")
            print(f"   First message preview:")
            if messages:
                msg = messages[0]
                print(f"   From: {msg.get('sender', 'Unknown')}")
                print(f"   Content: {msg.get('content', 'Unknown')[:100]}...")
                print(f"   Time: {msg.get('timestamp', 'Unknown')}")
        else:
            print(f"❌ No messages found")
        
        # Small delay between tests
        time.sleep(2)
    
    print(f"\n{'='*50}")
    print("Special handling test complete!")
    print("\n💡 If special sites work, you can use them like this:")
    print("   python sms_verification_checker.py")

if __name__ == "__main__":
    test_special_sites()
