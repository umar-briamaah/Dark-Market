import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def setup_driver():
    """Setup Chrome driver with anti-detection options"""
    chrome_options = Options()
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-blink-features=AutomationControlled')
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    
    driver = webdriver.Chrome(options=chrome_options)
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    return driver

def find_form_fields(url):
    """Find all form fields on the given URL"""
    driver = setup_driver()
    
    try:
        print(f"Navigating to: {url}")
        driver.get(url)
        time.sleep(5)  # Wait for page to load
        
        print("\n=== FORM FIELD ANALYSIS ===")
        
        # Find all input fields
        input_fields = driver.find_elements(By.TAG_NAME, "input")
        print(f"\nFound {len(input_fields)} input fields:")
        
        for i, field in enumerate(input_fields):
            field_type = field.get_attribute("type") or "text"
            field_name = field.get_attribute("name") or "No name"
            field_id = field.get_attribute("id") or "No ID"
            field_placeholder = field.get_attribute("placeholder") or "No placeholder"
            field_class = field.get_attribute("class") or "No class"
            
            print(f"\nField {i+1}:")
            print(f"  Type: {field_type}")
            print(f"  Name: {field_name}")
            print(f"  ID: {field_id}")
            print(f"  Placeholder: {field_placeholder}")
            print(f"  Class: {field_class}")
        
        # Find all form elements
        forms = driver.find_elements(By.TAG_NAME, "form")
        print(f"\nFound {len(forms)} forms:")
        
        for i, form in enumerate(forms):
            form_action = form.get_attribute("action") or "No action"
            form_method = form.get_attribute("method") or "No method"
            print(f"\nForm {i+1}:")
            print(f"  Action: {form_action}")
            print(f"  Method: {form_method}")
        
        # Look for specific field types that might be credit card related
        print("\n=== POTENTIAL CREDIT CARD FIELDS ===")
        
        # Common credit card field patterns
        cc_patterns = [
            "card", "credit", "cc", "number", "num", "exp", "expiry", "cvv", "cvc", 
            "amount", "money", "payment", "billing"
        ]
        
        for field in input_fields:
            field_name = field.get_attribute("name") or ""
            field_id = field.get_attribute("id") or ""
            field_placeholder = field.get_attribute("placeholder") or ""
            
            # Check if field might be credit card related
            field_text = f"{field_name} {field_id} {field_placeholder}".lower()
            
            for pattern in cc_patterns:
                if pattern in field_text:
                    print(f"\nPotential CC field found:")
                    print(f"  Name: {field.get_attribute('name')}")
                    print(f"  ID: {field.get_attribute('id')}")
                    print(f"  Type: {field.get_attribute('type')}")
                    print(f"  Placeholder: {field.get_attribute('placeholder')}")
                    break
        
        # Take a screenshot for manual inspection
        screenshot_path = "website_analysis.png"
        driver.save_screenshot(screenshot_path)
        print(f"\nScreenshot saved as: {screenshot_path}")
        
        print("\n=== RECOMMENDED FIELD MAPPINGS ===")
        print("Based on the analysis above, update your automation.py with the correct field names.")
        print("Common mappings:")
        print("- Credit card number: Look for fields with 'card', 'number', 'cc' in name/id")
        print("- Expiration date: Look for fields with 'exp', 'expiry', 'date' in name/id")
        print("- CVV: Look for fields with 'cvv', 'cvc', 'security' in name/id")
        print("- Amount: Look for fields with 'amount', 'money', 'payment' in name/id")
        
        input("\nPress Enter to close the browser...")
        
    except Exception as e:
        print(f"Error: {str(e)}")
    finally:
        driver.quit()

if __name__ == "__main__":
    url = input("Enter the website URL to analyze: ").strip()
    if not url:
        url = "https://netspend.com/add-funds"
    
    find_form_fields(url)
