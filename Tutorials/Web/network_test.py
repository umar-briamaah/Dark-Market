#!/usr/bin/env python3
"""
Network Diagnostic Script - Tests connectivity to various sites
"""

import requests
import socket
import time
import subprocess
import platform

def test_dns(domain):
    """Test DNS resolution"""
    try:
        ip = socket.gethostbyname(domain)
        return True, ip
    except socket.gaierror as e:
        return False, str(e)

def test_ping(host):
    """Test ping to host"""
    try:
        if platform.system().lower() == "windows":
            result = subprocess.run(['ping', '-n', '1', '-w', '5000', host], 
                                 capture_output=True, text=True, timeout=6)
        else:
            result = subprocess.run(['ping', '-c', '1', '-W', '5', host], 
                                 capture_output=True, text=True, timeout=6)
        
        return result.returncode == 0, result.stdout
    except subprocess.TimeoutExpired:
        return False, "Timeout"
    except Exception as e:
        return False, str(e)

def test_http(url, timeout=10):
    """Test HTTP connectivity"""
    try:
        response = requests.get(url, timeout=timeout, allow_redirects=True)
        return True, response.status_code, len(response.text)
    except requests.exceptions.Timeout:
        return False, "Timeout", 0
    except requests.exceptions.ConnectionError as e:
        return False, f"Connection Error: {e}", 0
    except Exception as e:
        return False, f"Error: {e}", 0

def test_https(url, timeout=10):
    """Test HTTPS connectivity"""
    try:
        response = requests.get(url, timeout=timeout, allow_redirects=True, verify=True)
        return True, response.status_code, len(response.text)
    except requests.exceptions.Timeout:
        return False, "Timeout", 0
    except requests.exceptions.ConnectionError as e:
        return False, f"Connection Error: {e}", 0
    except requests.exceptions.SSLError as e:
        return False, f"SSL Error: {e}", 0
    except Exception as e:
        return False, f"Error: {e}", 0

def main():
    print("Network Diagnostic Tool")
    print("=" * 50)
    
    # Test sites
    test_sites = [
        "google.com",
        "github.com", 
        "www.receive-sms-online.com",
        "sms-online.co",
        "receive-sms.com"
    ]
    
    for site in test_sites:
        print(f"\n{'='*20} {site} {'='*20}")
        
        # Test DNS
        print(f"DNS Resolution:")
        dns_ok, dns_result = test_dns(site)
        if dns_ok:
            print(f"  ✓ Resolved to: {dns_result}")
        else:
            print(f"  ✗ Failed: {dns_result}")
            continue
        
        # Test ping
        print(f"Ping Test:")
        ping_ok, ping_result = test_ping(site)
        if ping_ok:
            print(f"  ✓ Ping successful")
        else:
            print(f"  ✗ Ping failed: {ping_result}")
        
        # Test HTTP
        print(f"HTTP Test (port 80):")
        http_ok, http_status, http_size = test_http(f"http://{site}")
        if http_ok:
            print(f"  ✓ HTTP OK - Status: {http_status}, Size: {http_size} bytes")
        else:
            print(f"  ✗ HTTP failed: {http_status}")
        
        # Test HTTPS
        print(f"HTTPS Test (port 443):")
        https_ok, https_status, https_size = test_https(f"https://{site}")
        if https_ok:
            print(f"  ✓ HTTPS OK - Status: {https_status}, Size: {https_size} bytes")
        else:
            print(f"  ✗ HTTPS failed: {https_status}")
    
    print(f"\n{'='*50}")
    print("Network Diagnostic Complete")
    
    # Additional tests
    print(f"\nAdditional Tests:")
    
    # Test local network
    print(f"\nLocal Network:")
    try:
        local_ip = socket.gethostbyname(socket.gethostname())
        print(f"  Local IP: {local_ip}")
    except:
        print(f"  Could not determine local IP")
    
    # Test internet connectivity
    print(f"\nInternet Connectivity:")
    try:
        response = requests.get("https://httpbin.org/ip", timeout=5)
        if response.status_code == 200:
            ip_info = response.json()
            print(f"  Public IP: {ip_info.get('origin', 'Unknown')}")
        else:
            print(f"  Could not determine public IP")
    except Exception as e:
        print(f"  Internet test failed: {e}")
    
    # Test proxy settings
    print(f"\nProxy Settings:")
    try:
        proxies = requests.utils.getproxies()
        if proxies:
            for protocol, proxy in proxies.items():
                print(f"  {protocol}: {proxy}")
        else:
            print(f"  No proxy configured")
    except:
        print(f"  Could not check proxy settings")

if __name__ == "__main__":
    main()
