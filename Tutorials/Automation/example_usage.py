#!/usr/bin/env python3
"""
Example usage of Snapchat Automation
Demonstrates different ways to use the automation script
"""

from snapchat_automation import SnapchatAutomation
import time

def example_basic_usage():
    """Basic example of running the automation"""
    print("=== Basic Usage Example ===")
    
    # Create automation instance
    bot = SnapchatAutomation(headless=False)
    
    try:
        # Setup WebDriver
        if bot.setup_driver():
            print("✅ WebDriver setup successful")
            
            # Navigate to Snapchat and wait for manual login
            if bot.login_to_snapchat():
                print("✅ Login detected")
                
                # Run automation for 30 minutes, checking every 15 seconds
                print("🚀 Starting automation...")
                bot.run_automation_loop(duration_minutes=30, check_interval=15)
                
            else:
                print("❌ Login not detected")
        else:
            print("❌ WebDriver setup failed")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        bot.cleanup()
        print("🧹 Cleanup completed")

def example_custom_replies():
    """Example with custom reply configuration"""
    print("\n=== Custom Replies Example ===")
    
    bot = SnapchatAutomation(headless=False)
    
    try:
        if bot.setup_driver():
            print("✅ WebDriver setup successful")
            
            # Add custom replies for specific scenarios
            bot.add_custom_reply("urgent", "I'll get back to you ASAP! 🚀")
            bot.add_custom_reply("business", "Thanks for your business inquiry! 💼")
            bot.add_custom_reply("complaint", "I'm sorry to hear that. Let me help resolve this issue. 🛠️")
            bot.add_custom_reply("praise", "Thank you so much! Your feedback means a lot! 🙏")
            
            print("✅ Custom replies added")
            
            if bot.login_to_snapchat():
                print("✅ Login detected")
                print("🚀 Starting automation with custom replies...")
                bot.run_automation_loop(duration_minutes=60, check_interval=20)
                
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        bot.cleanup()

def example_quick_test():
    """Quick test to verify setup works"""
    print("\n=== Quick Test Example ===")
    
    bot = SnapchatAutomation(headless=False)
    
    try:
        if bot.setup_driver():
            print("✅ WebDriver setup successful")
            
            # Just navigate to Snapchat and wait a bit
            print("🌐 Navigating to Snapchat...")
            bot.driver.get('https://web.snapchat.com')
            
            print("⏳ Waiting 10 seconds for page to load...")
            time.sleep(10)
            
            print("✅ Quick test completed successfully")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        bot.cleanup()

def example_headless_mode():
    """Example running in headless mode (no browser UI)"""
    print("\n=== Headless Mode Example ===")
    
    # Note: Headless mode requires manual login to be completed differently
    print("⚠️  Headless mode is not recommended for initial testing")
    print("   Use regular mode first to ensure everything works")
    
    bot = SnapchatAutomation(headless=True)
    
    try:
        if bot.setup_driver():
            print("✅ Headless WebDriver setup successful")
            print("ℹ️  Browser is running in background")
            
            # In headless mode, you'd need to handle login differently
            # This is just a demonstration
            print("ℹ️  Headless mode setup completed")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        bot.cleanup()

if __name__ == "__main__":
    print("Snapchat Automation Examples")
    print("=" * 40)
    
    # Run examples
    example_basic_usage()
    example_custom_replies()
    example_quick_test()
    example_headless_mode()
    
    print("\n" + "=" * 40)
    print("All examples completed!")
    print("\nTo run the main automation:")
    print("python snapchat_automation.py")
