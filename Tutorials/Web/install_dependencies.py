#!/usr/bin/env python3
"""
Helper script to install dependencies with fallback options
"""

import subprocess
import sys
import os

def run_command(command):
    """Run a command and return success status"""
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✓ {command}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ {command}")
        print(f"  Error: {e.stderr}")
        return False

def install_package(package):
    """Install a single package"""
    return run_command(f"pip install {package}")

def main():
    print("SMS Scraper - Dependency Installer")
    print("=" * 40)
    
    # Core dependencies that should always work
    core_packages = [
        "requests==2.31.0",
        "beautifulsoup4==4.12.2",
        "fake-useragent==1.4.0",
        "python-dotenv==1.0.0"
    ]
    
    print("\nInstalling core dependencies...")
    for package in core_packages:
        install_package(package)
    
    print("\nTrying to install lxml (fast parser)...")
    if install_package("lxml>=4.9.0"):
        print("✓ lxml installed successfully!")
    else:
        print("✗ lxml failed to install (requires Visual C++ build tools)")
        print("  Trying alternative parser...")
        
        if install_package("html5lib==1.1"):
            print("✓ html5lib installed successfully as fallback!")
        else:
            print("✗ html5lib also failed to install")
            print("  Will use built-in HTML parser (slower but works)")
    
    print("\nTrying to install selenium...")
    if install_package("selenium==4.15.2"):
        print("✓ selenium installed successfully!")
    else:
        print("✗ selenium failed to install (optional)")
    
    print("\n" + "=" * 40)
    print("Installation complete!")
    print("\nTo test the scraper, run:")
    print("  python sms_scraper.py")
    print("\nIf you encounter issues, try:")
    print("  python install_dependencies.py")

if __name__ == "__main__":
    main()
