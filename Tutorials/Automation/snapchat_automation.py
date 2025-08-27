#!/usr/bin/env python3
"""
Snapchat Web Automation Script
Automated bot-based outreach with auto-replies on Snapchat web version
"""

import time
import random
import logging
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import sys
import chromedriver_autoinstaller

# Configure logging
file_handler = logging.FileHandler('snapchat_automation.log', encoding='utf-8')
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.WARNING)
logging.basicConfig(
	level=logging.INFO,
	format='%(asctime)s - %(levelname)s - %(message)s',
	handlers=[file_handler, console_handler]
)

# Attempt to ensure UTF-8 console on Windows
try:
	if hasattr(sys.stdout, "reconfigure"):
		sys.stdout.reconfigure(encoding='utf-8')
except Exception:
	pass

class SnapchatAutomation:
    def __init__(self, headless=False):
        """Initialize the Snapchat automation bot"""
        self.driver = None
        self.wait = None
        self.headless = headless
        self.username = None
        self.password = None
        self.auto_replies = [
            "Hey! How's it going? 😊",
            "Thanks for reaching out! 👋",
            "That's awesome! Tell me more 🤔",
            "Great to hear from you! ✨",
            "Thanks for the snap! 📸",
            "Love the energy! 🔥",
            "Keep it up! 💪",
            "You're doing great! 🌟",
            "Thanks for sharing! 🙏",
            "That's really cool! 😎"
        ]
        self.custom_replies = {}
        self.reply_delay_range = (2, 8)  # Random delay between replies in seconds
        
        # Try to load credentials from environment or config
        self.load_credentials()

    def setup_driver(self):
        """Set up Chrome WebDriver with appropriate options"""
        try:
            chrome_options = Options()
            
            if self.headless:
                chrome_options.add_argument("--headless=new")
            
            # Add other useful options
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--disable-notifications")
            chrome_options.add_argument("--log-level=3")
            chrome_options.add_argument("--disable-logging")
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation", "enable-logging"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            # First try chromedriver-autoinstaller (matches local Chrome)
            try:
                chromedriver_autoinstaller.install()
                self.driver = webdriver.Chrome(options=chrome_options)
                logging.info("Chrome WebDriver setup completed using chromedriver-autoinstaller")
            except Exception as e_auto:
                logging.warning(f"chromedriver-autoinstaller failed: {str(e_auto)}")
                
                # Next try webdriver-manager
                try:
                    from webdriver_manager.chrome import ChromeDriverManager
                    service = Service(ChromeDriverManager().install())
                    self.driver = webdriver.Chrome(service=service, options=chrome_options)
                    logging.info("Chrome WebDriver setup completed using webdriver-manager")
                except Exception as e_wdm:
                    logging.warning(f"webdriver-manager failed: {str(e_wdm)}")
                    logging.info("Trying to use system ChromeDriver...")
                    
                    # Fallback: try to use system ChromeDriver
                    try:
                        self.driver = webdriver.Chrome(options=chrome_options)
                        logging.info("Chrome WebDriver setup completed using system ChromeDriver")
                    except Exception as e_sys:
                        logging.error(f"System ChromeDriver also failed: {str(e_sys)}")
                        raise Exception("All ChromeDriver strategies failed")
            
            # Hide automation indicators
            try:
                self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            except Exception:
                pass
            
            # Set up wait object
            self.wait = WebDriverWait(self.driver, 20)
            
            return True
            
        except Exception as e:
            logging.error(f"Failed to setup WebDriver: {str(e)}")
            logging.error("Please ensure Google Chrome is installed and up to date")
            return False

    def load_credentials(self):
        """Load Snapchat credentials from environment variables or config file"""
        try:
            # Try environment variables first
            import os
            self.username = os.getenv('SNAPCHAT_USERNAME')
            self.password = os.getenv('SNAPCHAT_PASSWORD')
            
            if self.username and self.password:
                logging.info("Credentials loaded from environment variables")
                return True
            
            # Try loading from .env file
            try:
                from dotenv import load_dotenv
                load_dotenv()
                self.username = os.getenv('SNAPCHAT_USERNAME')
                self.password = os.getenv('SNAPCHAT_PASSWORD')
                
                if self.username and self.password:
                    logging.info("Credentials loaded from .env file")
                    return True
            except ImportError:
                pass
            
            # Try config file
            try:
                import config
                if hasattr(config, 'SNAPCHAT_USERNAME') and hasattr(config, 'SNAPCHAT_PASSWORD'):
                    self.username = config.SNAPCHAT_USERNAME
                    self.password = config.SNAPCHAT_PASSWORD
                    logging.info("Credentials loaded from config file")
                    return True
            except ImportError:
                pass
            
            logging.warning("No credentials found - will use manual login")
            return False
            
        except Exception as e:
            logging.warning(f"Error loading credentials: {str(e)}")
            return False

    def login_to_snapchat(self):
        """Navigate to Snapchat web and attempt automatic login"""
        try:
            logging.info("Navigating to Snapchat web...")
            
            # Try the direct accounts login URL first (more reliable)
            try:
                logging.info("Trying direct accounts login URL...")
                self.driver.get('https://accounts.snapchat.com/accounts/v2/login?continue=https%3A%2F%2Fweb.snapchat.com%2F')
                time.sleep(5)
                
                # Try automatic login on accounts page
                if self.attempt_automatic_login():
                    return True
                    
            except Exception as e:
                logging.warning(f"Direct accounts login failed: {str(e)}")
            
            # Fallback to web.snapchat.com
            logging.info("Trying web.snapchat.com as fallback...")
            self.driver.get('https://web.snapchat.com')
            time.sleep(5)
            
            # First try automatic login
            if self.attempt_automatic_login():
                return True
            
            # If automatic login fails, fall back to manual
            logging.info("Automatic login failed - falling back to manual login")
            return self.wait_for_manual_login()
                
        except Exception as e:
            logging.error(f"Error during login process: {str(e)}")
            return False
    
    def wait_for_manual_login(self):
        """Wait for user to manually log in to Snapchat"""
        logging.info("=" * 50)
        logging.info("MANUAL LOGIN REQUIRED:")
        logging.info("1. Complete your Snapchat login in the browser")
        logging.info("2. Wait for the chat interface to load")
        logging.info("3. Press Enter in this terminal when ready")
        logging.info("=" * 50)
        
        try:
            input("Press Enter when you're logged in and see the chat interface...")
            logging.info("User confirmed login completion - proceeding with automation")
            return True
        except KeyboardInterrupt:
            logging.info("Login confirmation interrupted by user")
            return False

    def attempt_automatic_login(self):
        """Attempt to automatically log in to Snapchat"""
        if not self.username or not self.password:
            logging.info("No credentials available for automatic login")
            return False
        
        try:
            logging.info("Attempting automatic login...")
            
            # Wait longer for page to fully load and any dynamic content
            time.sleep(8)
            
            # Try to find and click any "Log In" or "Use Password" buttons first
            # Snapchat often shows these buttons before revealing the password field
            login_cta_selectors = [
                'button:contains("Log In")',
                'button:contains("Sign In")',
                'button:contains("Use Password")',
                'button:contains("Continue")',
                'a:contains("Log In")',
                'a:contains("Sign In")'
            ]
            
            for selector in login_cta_selectors:
                try:
                    if 'contains' in selector:
                        buttons = self.driver.find_elements(By.TAG_NAME, 'button')
                        links = self.driver.find_elements(By.TAG_NAME, 'a')
                        all_elements = buttons + links
                        
                        for element in all_elements:
                            element_text = element.text.lower()
                            if any(word in element_text for word in ['log in', 'sign in', 'use password', 'continue']):
                                if element.is_displayed() and element.is_enabled():
                                    logging.info(f"Found login CTA button: {element.text}")
                                    element.click()
                                    time.sleep(3)  # Wait for form to appear
                                    break
                        else:
                            continue
                        break
                except Exception as e:
                    logging.debug(f"Error with selector {selector}: {str(e)}")
                    continue
            
            # Now try to find the username field with multiple strategies
            username_selectors = [
                'input[type="text"]',
                'input[name="username"]',
                'input[data-testid="username-input"]',
                'input[placeholder*="username"]',
                'input[placeholder*="Username"]',
                'input[placeholder*="email"]',
                'input[placeholder*="Email"]',
                'input[autocomplete="username"]',
                'input[autocomplete="email"]',
                'input[type="email"]',
                'input[id*="username"]',
                'input[id*="email"]'
            ]
            
            username_field = None
            for selector in username_selectors:
                try:
                    # Wait a bit for each selector
                    time.sleep(1)
                    username_field = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if username_field.is_displayed() and username_field.is_enabled():
                        logging.info(f"Found username field with selector: {selector}")
                        break
                except NoSuchElementException:
                    continue
            
            if not username_field:
                logging.warning("Username field not found - may already be logged in or page not loaded")
                # Try to check if we're already logged in
                if self.check_login_success():
                    logging.info("Already logged in!")
                    return True
                return False
            
            # Try to find the password field with multiple strategies
            password_selectors = [
                'input[type="password"]',
                'input[name="password"]',
                'input[data-testid="password-input"]',
                'input[placeholder*="password"]',
                'input[placeholder*="Password"]',
                'input[autocomplete="current-password"]',
                'input[id*="password"]'
            ]
            
            password_field = None
            for selector in password_selectors:
                try:
                    time.sleep(1)
                    password_field = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if password_field.is_displayed() and password_field.is_enabled():
                        logging.info(f"Found password field with selector: {selector}")
                        break
                except NoSuchElementException:
                    continue
            
            if not password_field:
                logging.warning("Password field not found - trying to scroll and search more")
                # Try scrolling to find hidden fields
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)
                self.driver.execute_script("window.scrollTo(0, 0);")
                time.sleep(2)
                
                # Try again with all selectors
                for selector in password_selectors:
                    try:
                        password_field = self.driver.find_element(By.CSS_SELECTOR, selector)
                        if password_field.is_displayed() and password_field.is_enabled():
                            logging.info(f"Found password field after scrolling: {selector}")
                            break
                    except NoSuchElementException:
                        continue
                
                if not password_field:
                    logging.error("Password field still not found after scrolling")
                    return False
            
            # Clear and fill credentials with better timing
            try:
                username_field.clear()
                time.sleep(0.5)
                username_field.send_keys(self.username)
                time.sleep(1)
                
                password_field.clear()
                time.sleep(0.5)
                password_field.send_keys(self.password)
                time.sleep(1)
                
                logging.info("Credentials entered successfully")
            except Exception as e:
                logging.error(f"Error entering credentials: {str(e)}")
                return False
            
            # Try to find and click login button with multiple strategies
            login_button_selectors = [
                'button[type="submit"]',
                'button[data-testid="login-button"]',
                'button[data-testid="signin-button"]',
                'input[type="submit"]',
                'button:contains("Log In")',
                'button:contains("Sign In")',
                'button:contains("Login")',
                'button:contains("Signin")',
                'button:contains("Continue")'
            ]
            
            login_button = None
            for selector in login_button_selectors:
                try:
                    if 'contains' in selector:
                        # Handle text-based selectors
                        buttons = self.driver.find_elements(By.TAG_NAME, 'button')
                        for btn in buttons:
                            btn_text = btn.text.lower()
                            if any(word in btn_text for word in ['log in', 'sign in', 'login', 'signin', 'continue']):
                                if btn.is_displayed() and btn.is_enabled():
                                    login_button = btn
                                    logging.info(f"Found login button with text: {btn.text}")
                                    break
                        if login_button:
                            break
                    else:
                        login_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                        if login_button.is_displayed() and login_button.is_enabled():
                            logging.info(f"Found login button with selector: {selector}")
                            break
                except NoSuchElementException:
                    continue
            
            if login_button:
                try:
                    login_button.click()
                    logging.info("Login button clicked - waiting for authentication...")
                    
                    # Wait longer for authentication and page load
                    time.sleep(8)
                    
                    # Check if login was successful
                    try:
                        # Look for error messages
                        error_selectors = [
                            '.error-message',
                            '.login-error',
                            '[data-testid="error-message"]',
                            '.alert-error',
                            '.error',
                            '[role="alert"]',
                            '.alert',
                            '.notification-error'
                        ]
                        
                        for selector in error_selectors:
                            try:
                                error_element = self.driver.find_element(By.CSS_SELECTOR, selector)
                                if error_element.is_displayed():
                                    error_text = error_element.text
                                    logging.warning(f"Login failed: {error_text}")
                                    return False
                            except NoSuchElementException:
                                continue
                        
                        # Check if we're redirected to main interface
                        if self.check_login_success():
                            logging.info("Automatic login successful!")
                            return True
                        else:
                            logging.warning("Login status unclear - may need manual intervention")
                            return False
                            
                    except Exception as e:
                        logging.warning(f"Error checking login status: {str(e)}")
                        return False
                except Exception as e:
                    logging.error(f"Error clicking login button: {str(e)}")
                    return False
            else:
                logging.warning("Login button not found")
                return False
                
        except Exception as e:
            logging.error(f"Error during automatic login: {str(e)}")
            return False

    def check_login_success(self):
        """Check if login was successful by looking for chat interface elements"""
        try:
            # Check for various elements that indicate successful login
            possible_selectors = [
                '[data-testid="chat-list"]',
                '[data-testid="conversation-list"]',
                '.chat-list',
                '.conversation-list',
                '[data-testid="friends-list"]',
                '.friends-list',
                '[data-testid="camera-button"]',
                '.camera-button'
            ]
            
            for selector in possible_selectors:
                try:
                    element = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if element.is_displayed():
                        logging.info(f"Login success confirmed by detecting: {selector}")
                        return True
                except NoSuchElementException:
                    continue
            
            return False
            
        except Exception as e:
            logging.warning(f"Error checking login success: {str(e)}")
            return False

    def monitor_new_chats(self):
        """Monitor for new incoming chats"""
        try:
            # Look for new chat indicators
            new_chat_indicators = self.driver.find_elements(By.CSS_SELECTOR, '[data-testid="unread-indicator"]')
            
            if new_chat_indicators:
                logging.info(f"Found {len(new_chat_indicators)} new chat(s)")
                return True
            
            return False
            
        except Exception as e:
            logging.error(f"Error monitoring new chats: {str(e)}")
            return False
    
    def get_chat_list(self):
        """Get list of available chats"""
        try:
            # Wait for chat list to load
            chat_list = self.wait.until(EC.presence_of_all_elements_located(
                (By.CSS_SELECTOR, '[data-testid="chat-item"]')
            ))
            
            chats = []
            for chat in chat_list:
                try:
                    name = chat.find_element(By.CSS_SELECTOR, '[data-testid="chat-name"]').text
                    unread = len(chat.find_elements(By.CSS_SELECTOR, '[data-testid="unread-indicator"]')) > 0
                    chats.append({
                        'element': chat,
                        'name': name,
                        'unread': unread
                    })
                except NoSuchElementException:
                    continue
            
            return chats
            
        except Exception as e:
            logging.error(f"Error getting chat list: {str(e)}")
            return []
    
    def open_chat(self, chat_element):
        """Open a specific chat conversation"""
        try:
            chat_element.click()
            time.sleep(2)  # Wait for chat to load
            
            # Wait for chat messages to appear
            self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="chat-messages"]')))
            logging.info("Chat opened successfully")
            return True
            
        except Exception as e:
            logging.error(f"Error opening chat: {str(e)}")
            return False
    
    def send_auto_reply(self, message=None):
        """Send an automated reply to the current chat"""
        try:
            if not message:
                message = random.choice(self.auto_replies)
            
            input_field = self.wait.until(EC.element_to_be_clickable(
                (By.CSS_SELECTOR, '[data-testid="chat-input"]')
            ))
            input_field.clear()
            input_field.send_keys(message)
            
            send_button = self.driver.find_element(By.CSS_SELECTOR, '[data-testid="send-button"]')
            send_button.click()
            
            delay = random.uniform(*self.reply_delay_range)
            time.sleep(delay)
            
            logging.info("Auto-reply sent")
            return True
            
        except Exception as e:
            logging.error(f"Error sending auto-reply: {str(e)}")
            return False
    
    def process_unread_chats(self):
        """Process all unread chats with auto-replies"""
        try:
            chats = self.get_chat_list()
            unread_chats = [chat for chat in chats if chat['unread']]
            
            if not unread_chats:
                logging.info("No unread chats found")
                return 0
            
            processed_count = 0
            
            for chat in unread_chats:
                try:
                    logging.info(f"Processing unread chat from: {chat['name']}")
                    
                    # Open the chat
                    if self.open_chat(chat['element']):
                        # Send auto-reply
                        if self.send_auto_reply():
                            processed_count += 1
                            logging.info(f"Successfully processed chat from {chat['name']}")
                        
                        # Go back to chat list
                        back_button = self.driver.find_element(By.CSS_SELECTOR, '[data-testid="back-button"]')
                        back_button.click()
                        time.sleep(1)
                    
                except Exception as e:
                    logging.error(f"Error processing chat from {chat['name']}: {str(e)}")
                    continue
            
            logging.info(f"Processed {processed_count} unread chats")
            return processed_count
            
        except Exception as e:
            logging.error(f"Error processing unread chats: {str(e)}")
            return 0
    
    def add_custom_reply(self, trigger_word, reply_message):
        """Add a custom reply for specific trigger words"""
        self.custom_replies[trigger_word.lower()] = reply_message
        # Avoid printing emojis to console to prevent encoding errors
        logging.info(f"Added custom reply for '{trigger_word}'")
    
    def run_automation_loop(self, duration_minutes=60, check_interval=30):
        """Run the main automation loop"""
        try:
            logging.info(f"Starting automation loop for {duration_minutes} minutes")
            logging.info(f"Checking for new chats every {check_interval} seconds")
            
            start_time = time.time()
            end_time = start_time + (duration_minutes * 60)
            
            while time.time() < end_time:
                try:
                    # Check for new chats
                    if self.monitor_new_chats():
                        # Process unread chats
                        processed = self.process_unread_chats()
                        if processed > 0:
                            logging.info(f"Processed {processed} new chats")
                    
                    # Wait before next check
                    time.sleep(check_interval)
                    
                except KeyboardInterrupt:
                    logging.info("Automation interrupted by user")
                    break
                except Exception as e:
                    logging.error(f"Error in automation loop: {str(e)}")
                    time.sleep(check_interval)
                    continue
            
            logging.info("Automation loop completed")
            
        except Exception as e:
            logging.error(f"Error running automation loop: {str(e)}")
    
    def cleanup(self):
        """Clean up resources"""
        try:
            if self.driver:
                try:
                    # Try graceful shutdown first
                    self.driver.quit()
                    logging.info("WebDriver closed successfully")
                except Exception as e:
                    logging.warning(f"Error during WebDriver cleanup: {str(e)}")
                    # Force close if normal cleanup fails
                    try:
                        self.driver.close()
                        logging.info("WebDriver force-closed")
                    except Exception as e2:
                        logging.warning(f"Force close also failed: {str(e2)}")
                        # Last resort - just delete the reference
                        try:
                            del self.driver
                            self.driver = None
                        except:
                            pass
        except Exception as e:
            logging.error(f"Error during cleanup: {str(e)}")
        finally:
            # Ensure driver is None
            self.driver = None

def main():
    """Main function to run the Snapchat automation"""
    automation = None
    
    try:
        # Initialize automation
        automation = SnapchatAutomation(headless=False)
        
        # Setup WebDriver
        if not automation.setup_driver():
            logging.error("Failed to setup WebDriver. Exiting.")
            return
        
        # Login to Snapchat
        if not automation.login_to_snapchat():
            logging.warning("Login may not be complete. Continuing anyway...")
        
        # Add some custom replies if needed
        automation.add_custom_reply("hello", "Hi there! Thanks for reaching out! 👋")
        automation.add_custom_reply("help", "I'm here to help! What do you need? 🤔")
        
        # Run automation loop (check every 30 seconds for 2 hours)
        automation.run_automation_loop(duration_minutes=120, check_interval=30)
        
    except KeyboardInterrupt:
        logging.info("Program interrupted by user")
    except Exception as e:
        logging.error(f"Unexpected error: {str(e)}")
    finally:
        if automation:
            automation.cleanup()

if __name__ == "__main__":
    main()
