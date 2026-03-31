# auth.py
import time
import os
import config
from utils import logger, human_delay, screenshot
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

def is_logged_in(driver) -> bool:
    """Check if the session is currently logged in."""
    logger.info("Checking login status on current page...")
    
    try:
        # Check for avatar or logout link without navigating away
        avatar = driver.find_elements(By.CSS_SELECTOR, '[data-testid="user-avatar"]')
        logout = driver.find_elements(By.CSS_SELECTOR, 'a[href*="logout"]')
        
        if avatar or logout:
            return True
        return False
    except Exception as e:
        logger.warning(f"Error checking login status: {e}")
        return False

def _handle_missing_element(driver, selector: str):
    """Helper to take screenshot, dump HTML, and raise clear error."""
    logger.error(f"Element not found within 15 seconds: {selector}")
    screenshot(driver, "login_missing_element")
    
    os.makedirs("logs", exist_ok=True)
    source_path = os.path.join("logs", "login_page_source.html")
    with open(source_path, "w", encoding="utf-8") as f:
        f.write(driver.page_source)
    logger.info(f"Page source saved to {source_path}")
    
    raise Exception(f"Failed to find login element '{selector}'. See {source_path} for details.")

def login(driver, email: str, password: str) -> None:
    """Perform the login flow."""
    logger.info("Starting login flow...")
    driver.get(config.SITE_URL + "login/")
    
    logger.info("Waiting 5 seconds for login page to fully render...")
    time.sleep(5)

    logger.info("Taking screenshot of login page...")
    screenshot(driver, "login_page_loaded")

    try:
        # Check for Cloudflare/Cookiebot in source
        page_source = driver.page_source.lower()
        if "cloudflare" in page_source and "challenge" in page_source:
            logger.warning("Cloudflare challenge detected! Waiting 15s to pass automatically...")
            time.sleep(15)
            screenshot(driver, "after_cloudflare_wait")
        
        if "cookiebot" in page_source or "onetrust" in page_source:
            logger.info("Found Cookie consent module in page source. Looking for Accept button...")
            try:
                cookie_wait = WebDriverWait(driver, 3)
                accept_btns = cookie_wait.until(EC.presence_of_all_elements_located((
                    By.CSS_SELECTOR, "#CybotCookiebotDialogBodyLevelButtonLevelOptinAllowAll, #onetrust-accept-btn-handler, button[id*='accept' i]"
                )))
                for btn in accept_btns:
                    if btn.is_displayed():
                        driver.execute_script("arguments[0].click();", btn)
                        logger.info("Accepted cookies via Javascript.")
                        human_delay(1, 2)
                        break
            except TimeoutException:
                logger.info("No cookie banner appeared.")

        wait = WebDriverWait(driver, 15)
        
        # --- Email Input ---
        try:
            # The actual HTML uses name="identifier" for the username/email field
            email_input = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, 'input[name="identifier"]')))
            driver.execute_script("arguments[0].scrollIntoView(true); arguments[0].click();", email_input)
            email_input.clear()
            email_input.send_keys(email)
            human_delay(0.5, 1.5)
        except TimeoutException:
            _handle_missing_element(driver, 'input[name="identifier"]')

        # --- Password Input ---
        try:
            password_input = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, 'input[name="password"]')))
            driver.execute_script("arguments[0].scrollIntoView(true); arguments[0].click();", password_input)
            password_input.clear()
            password_input.send_keys(password)
            human_delay(0.5, 1.5)
        except TimeoutException:
            _handle_missing_element(driver, 'input[name="password"]')

        # Log typed values
        masked_password = "*" * len(password)
        logger.info(f"Filled credentials -> Email: {email}, Password: {masked_password}")

        # --- Submit Button ---
        try:
            submit_btn = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, 'button[type="submit"]')))
            driver.execute_script("arguments[0].scrollIntoView(true); arguments[0].click();", submit_btn)
        except TimeoutException:
            _handle_missing_element(driver, 'button[type="submit"]')
        
        logger.info("Login form submitted. Taking screenshot...")
        screenshot(driver, "login_submitted")
        
        logger.info("Monitoring URL changes for up to 15 seconds...")
        for i in range(5):
            time.sleep(3)
            logger.info(f"Post-submit [{i*3+3}s] Current URL: {driver.current_url}")
        
        if "login" in driver.current_url.lower():
            logger.warning("Still on login page. Credentials may be incorrect or CAPTCHA required.")
            raise Exception("Login failed. Check credentials or CAPTCHA.")
            
        logger.info("Login successful.")

    except Exception as e:
        logger.error(f"Login issue: {e}")
        raise

def ensure_logged_in(driver, email: str, password: str) -> None:
    """Ensure the user is logged in before proceeding."""
    logged_in = is_logged_in(driver)
    logger.info(f"is_logged_in() returned: {logged_in}")
    
    if not logged_in:
        login(driver, email, password)
