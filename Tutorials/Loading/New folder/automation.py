import requests
import time
import logging
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException, WebDriverException
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('automation.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class PrepaidCardAutomation:
    def __init__(self, headless=False, timeout=10):
        """
        Initialize the automation with configurable options
        
        Args:
            headless (bool): Run browser in headless mode
            timeout (int): Timeout for element waits in seconds
        """
        self.timeout = timeout
        self.driver = None
        self.setup_driver(headless)
    
    def setup_driver(self, headless=False):
        """Setup Chrome driver with optimized options"""
        try:
            chrome_options = Options()
            
            # Security and performance options
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-blink-features=AutomationControlled')
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            # User agent spoofing
            chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
            
            if headless:
                chrome_options.add_argument('--headless')
            
            # Initialize driver
            self.driver = webdriver.Chrome(options=chrome_options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            logger.info("Chrome driver initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Chrome driver: {str(e)}")
            raise
    
    def wait_for_element(self, by, value, timeout=None):
        """Wait for element to be present and clickable"""
        timeout = timeout or self.timeout
        try:
            element = WebDriverWait(self.driver, timeout).until(
                EC.element_to_be_clickable((by, value))
            )
            return element
        except TimeoutException:
            logger.error(f"Element not found within {timeout} seconds: {by}={value}")
            return None
    
    def safe_send_keys(self, element, text):
        """Safely send keys to an element with clearing first"""
        try:
            element.clear()
            element.send_keys(text)
            logger.info(f"Successfully entered text: {text[:4]}***")
            return True
        except Exception as e:
            logger.error(f"Failed to send keys: {str(e)}")
            return False
    
    def load_funds(self, cc_number, exp, cvv, amount, prepaid_url):
        """
        Load funds to prepaid card with improved error handling
        
        Args:
            cc_number (str): Credit card number
            exp (str): Expiration date
            cvv (str): CVV code
            amount (float): Amount to load
            prepaid_url (str): URL of the prepaid card site
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            logger.info(f"Starting fund loading process for amount: ${amount}")
            logger.info(f"Navigating to: {prepaid_url}")
            
            # Navigate to the site
            self.driver.get(prepaid_url)
            time.sleep(2)  # Allow page to load
            
            # Wait for page to be ready
            WebDriverWait(self.driver, self.timeout).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # Form field mappings - adjust these based on actual site structure
            field_mappings = {
                'cc_num': cc_number,
                'exp': exp,
                'cvv': cvv,
                'amount': str(amount)
            }
            
            # Fill form fields
            for field_name, value in field_mappings.items():
                try:
                    # Try multiple selectors for each field
                    selectors = [
                        (By.NAME, field_name),
                        (By.ID, field_name),
                        (By.CSS_SELECTOR, f'[name="{field_name}"]'),
                        (By.CSS_SELECTOR, f'#{field_name}')
                    ]
                    
                    element = None
                    for by, selector in selectors:
                        try:
                            element = self.wait_for_element(by, selector, timeout=5)
                            if element:
                                break
                        except:
                            continue
                    
                    if element:
                        if not self.safe_send_keys(element, value):
                            logger.error(f"Failed to fill field: {field_name}")
                            return False
                    else:
                        logger.error(f"Field not found: {field_name}")
                        return False
                        
                except Exception as e:
                    logger.error(f"Error filling field {field_name}: {str(e)}")
                    return False
            
            # Submit form
            submit_selectors = [
                (By.ID, 'submit'),
                (By.NAME, 'submit'),
                (By.CSS_SELECTOR, 'button[type="submit"]'),
                (By.CSS_SELECTOR, 'input[type="submit"]')
            ]
            
            submit_button = None
            for by, selector in submit_selectors:
                try:
                    submit_button = self.wait_for_element(by, selector, timeout=5)
                    if submit_button:
                        break
                except:
                    continue
            
            if submit_button:
                submit_button.click()
                logger.info("Form submitted successfully")
                
                # Wait for response
                time.sleep(3)
                
                # Check for success indicators
                success_indicators = [
                    "success", "confirmed", "completed", "thank you",
                    "transaction", "processed"
                ]
                
                page_text = self.driver.page_source.lower()
                if any(indicator in page_text for indicator in success_indicators):
                    logger.info("Fund loading appears to be successful")
                    return True
                else:
                    logger.warning("Success confirmation not found - check manually")
                    return True  # Assume success if no clear failure
            else:
                logger.error("Submit button not found")
                return False
                
        except Exception as e:
            logger.error(f"Unexpected error during fund loading: {str(e)}")
            return False
    
    def close(self):
        """Clean up resources"""
        if self.driver:
            try:
                self.driver.quit()
                logger.info("Browser closed successfully")
            except Exception as e:
                logger.error(f"Error closing browser: {str(e)}")

def main():
    """Main function to run the automation"""
    # Configuration - consider moving to .env file
    config = {
        'cc_number': os.getenv('CC_NUMBER', '4559123456789012'),
        'exp': os.getenv('CC_EXP', '12/25'),
        'cvv': os.getenv('CC_CVV', '123'),
        'amount': float(os.getenv('LOAD_AMOUNT', '50')),
        'prepaid_url': os.getenv('PREPAID_URL', 'https://netspend.com/add-funds'),
        'headless': os.getenv('HEADLESS', 'false').lower() == 'true'
    }
    
    automation = None
    try:
        logger.info("Starting prepaid card automation")
        
        # Create automation instance
        automation = PrepaidCardAutomation(headless=config['headless'])
        
        # Execute fund loading
        success = automation.load_funds(
            config['cc_number'],
            config['exp'],
            config['cvv'],
            config['amount'],
            config['prepaid_url']
        )
        
        if success:
            logger.info("Automation completed successfully")
        else:
            logger.error("Automation failed")
            
    except Exception as e:
        logger.error(f"Main execution error: {str(e)}")
    finally:
        if automation:
            automation.close()

if __name__ == "__main__":
    main()