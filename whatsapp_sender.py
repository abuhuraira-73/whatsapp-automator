# whatsapp_sender.py

import time
import random
import urllib.parse
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.common.exceptions import TimeoutException

class WhatsappSender:
    def __init__(self):
        self.driver = None
        self.wait = None
        self.numbers = []
        self.message = ""

    def setup_driver(self):
        """Sets up the Selenium WebDriver."""
        print("Setting up Chrome driver...")
        try:
            service = Service(ChromeDriverManager().install())
            options = webdriver.ChromeOptions()
            self.driver = webdriver.Chrome(service=service, options=options)
            self.wait = WebDriverWait(self.driver, 60) # Increased wait time to 60 seconds
            print("Driver setup complete.")
            return True
        except Exception as e:
            print(f"Error setting up driver: {e}")
            return False

    def load_data(self):
        """Loads numbers and message from text files."""
        print("Loading numbers and message...")
        try:
            with open("numbers.txt", "r") as f:
                self.numbers = [line.strip() for line in f if line.strip()]
            
            with open("message.txt", "r", encoding="utf-8") as f:
                self.message = f.read().strip()

            if not self.numbers:
                print("Error: numbers.txt is empty or contains no valid numbers.")
                return False
            if not self.message:
                print("Error: message.txt is empty.")
                return False
            
            print(f"Loaded {len(self.numbers)} numbers.")
            return True
        except FileNotFoundError as e:
            print(f"Error: {e.filename} not found. Please create it.")
            return False

    def login_to_whatsapp(self):
        """Navigates to WhatsApp Web and waits for user login."""
        print("\nNavigating to WhatsApp Web...")
        self.driver.get("https://web.whatsapp.com")
        
        print("\n" + "="*50)
        print("ACTION REQUIRED: Please scan the QR code with your phone to log in.")
        print("The script will wait for you to log in...")
        print("="*50)
        
        try:
            # Wait for the main side panel to appear, which is a more reliable
            # indicator of being logged in than a specific search bar.
            login_indicator_selector = (By.ID, "side")
            
            self.wait.until(EC.presence_of_element_located(login_indicator_selector))
            print("\nLogin successful!")
            time.sleep(5) # Wait a bit for the page to fully load
            return True
        except TimeoutException:
            print("Login failed or timed out. The QR code was not scanned in time.")
            return False

    def send_message(self, number):
        """Constructs URL and sends message to a single number."""
        try:
            encoded_message = urllib.parse.quote(self.message)
            url = f"https://web.whatsapp.com/send?phone={number}"
            
            self.driver.get(url)
            
            # Wait for the message input box to be clickable using a more stable selector
            message_box_selector = (By.CSS_SELECTOR, "div[title='Type a message']")
            message_box = self.wait.until(EC.element_to_be_clickable(message_box_selector))
            
            # Check for "Phone number shared via url is invalid"
            time.sleep(random.uniform(2, 4)) # wait for invalid number popup to potentially appear
            invalid_number_popup = self.driver.find_elements(By.XPATH, "//*[contains(text(), 'Phone number shared via url is invalid')]")
            if invalid_number_popup:
                print(f"-> ❌ Invalid or incorrect number: {number}")
                return False
            
            # Use JS to set value for reliability with multi-line messages
            self.driver.execute_script("arguments[0].innerHTML = arguments[1];", message_box, self.message)
            message_box.send_keys(" ") # Trigger send button to appear

            # Wait for send button to be clickable
            send_button_selector = (By.CSS_SELECTOR, "button[data-testid='compose-btn-send']")
            send_button = self.wait.until(EC.element_to_be_clickable(send_button_selector))
            
            time.sleep(random.uniform(1, 2)) # Small pause before sending
            send_button.click()
            
            # Wait a moment for the message to appear as sent
            time.sleep(random.uniform(2, 4))
            print(f"-> ✅ Message sent to {number}")
            return True

        except TimeoutException:
            print(f"-> ❌ Timed out waiting for page elements for number: {number}. Maybe a bad link or slow connection.")
            return False
        except Exception as e:
            print(f"-> ❌ An unexpected error occurred for number {number}: {e}")
            return False

    def run(self):
        """Main execution function."""
        print("🤖 Starting WhatsApp Message Sender")
        print("="*40)
        
        if not self.load_data():
            return
            
        if not self.setup_driver():
            return

        if not self.login_to_whatsapp():
            self.driver.quit()
            return
            
        print("\nStarting to send messages...")
        successful_sends = 0
        failed_sends = 0

        for i, number in enumerate(self.numbers):
            print(f"\n[{i+1}/{len(self.numbers)}] Processing number: {number}")
            
            if self.send_message(number):
                successful_sends += 1
            else:
                failed_sends += 1
            
            # IMPORTANT: Wait a random amount of time between messages
            # to avoid being detected as a bot.
            if i < len(self.numbers) - 1:
                # Longer delays are safer. Sending too fast will get you banned.
                # Average of 1 minute per message
                delay = random.uniform(45, 75) 
                print(f"-> ⏳ Waiting for {delay:.1f} seconds before next message...")
                time.sleep(delay)

        print("\n" + "="*50)
        print("🎉 Sending Complete!")
        print(f"Total Messages: {len(self.numbers)}")
        print(f"✅ Successful: {successful_sends}")
        print(f"❌ Failed: {failed_sends}")
        print("="*50)
        
        time.sleep(10)
        self.driver.quit()
        print("Browser closed.")


def main():
    """Main entry point"""
    print("\n" + "="*60)
    print("⚠️  DISCLAIMER & WARNING")
    print("="*60)
    print("This tool automates WhatsApp and is against their Terms of Service.")
    print("Sending bulk messages, even to contacts, can get your account BANNED.")
    print("Use this tool responsibly and at your own risk.")
    print("The author is not responsible for any consequences.")
    print("It is recommended to use a secondary/test account, not your primary one.")
    print("="*60)
    
    confirm = input("\nDo you understand and accept all risks? (y/N): ").lower()
    if confirm != 'y':
        print("Exiting...")
        return

    sender = WhatsappSender()
    sender.run()

if __name__ == "__main__":
    main()
