#!/usr/bin/env python3
"""
Alternative SMS Sites - Test multiple SMS receiving services
"""

import requests
import time
from datetime import datetime

def test_site_connectivity(url, timeout=10):
    """Test if a site is accessible"""
    try:
        response = requests.get(url, timeout=timeout, allow_redirects=True)
        return True, response.status_code, len(response.text)
    except requests.exceptions.Timeout:
        return False, "Timeout", 0
    except requests.exceptions.ConnectionError:
        return False, "Connection Error", 0
    except Exception as e:
        return False, f"Error: {e}", 0

def main():
    print("🔍 Testing Alternative SMS Receiving Sites")
    print("=" * 60)
    
    # List of alternative SMS sites to test
    sites = [
        {
            'name': 'receive-sms-online.com',
            'url': 'https://www.receive-sms-online.com',
            'description': 'Primary SMS receiving service'
        },
        {
            'name': 'sms-online.co',
            'url': 'https://sms-online.co',
            'description': 'Alternative SMS service'
        },
        {
            'name': 'receive-sms.com',
            'url': 'https://receive-sms.com',
            'description': 'Another SMS receiving option'
        },
        {
            'name': 'receive-sms-now.com',
            'url': 'https://receive-sms-now.com',
            'description': 'SMS receiving service'
        },
        {
            'name': 'sms-receive.net',
            'url': 'https://sms-receive.net',
            'description': 'SMS receiving network'
        },
        {
            'name': 'receive-sms-online.info',
            'url': 'https://receive-sms-online.info',
            'description': 'Alternative domain'
        },
        {
            'name': 'sms-activate.org',
            'url': 'https://sms-activate.org',
            'description': 'SMS activation service'
        },
        {
            'name': '5sim.net',
            'url': 'https://5sim.net',
            'description': '5SIM service'
        }
    ]
    
    working_sites = []
    
    for i, site in enumerate(sites, 1):
        print(f"\n{'='*20} {i}/{len(sites)} {'='*20}")
        print(f"Testing: {site['name']}")
        print(f"URL: {site['url']}")
        print(f"Description: {site['description']}")
        
        # Test connectivity
        accessible, status, size = test_site_connectivity(site['url'])
        
        if accessible:
            print(f"✅ Status: {status}, Size: {size} bytes")
            working_sites.append(site)
        else:
            print(f"❌ Failed: {status}")
        
        # Small delay between tests
        time.sleep(1)
    
    print(f"\n{'='*60}")
    print("📊 RESULTS SUMMARY")
    print(f"{'='*60}")
    
    if working_sites:
        print(f"✅ Found {len(working_sites)} working sites:")
        for site in working_sites:
            print(f"   • {site['name']} - {site['url']}")
        
        print(f"\n🚀 You can use these working sites!")
        print(f"💡 Try the verification checker with a working site:")
        print(f"   python sms_verification_checker.py")
        
    else:
        print(f"❌ No SMS sites are currently accessible")
        print(f"💡 This suggests they may be blocked by your ISP/network")
        print(f"🔧 Solutions to try:")
        print(f"   1. Use a VPN to bypass blocking")
        print(f"   2. Try from a different network (mobile hotspot)")
        print(f"   3. Check if sites are down globally")
        print(f"   4. Look for alternative SMS services")
    
    print(f"\n💡 Alternative approaches:")
    print(f"   • Use email-based verification instead")
    print(f"   • Try mobile apps that provide virtual numbers")
    print(f"   • Use services like TextNow or Google Voice")
    print(f"   • Check if your carrier offers SMS forwarding")

if __name__ == "__main__":
    main()
