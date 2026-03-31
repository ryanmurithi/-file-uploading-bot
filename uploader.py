# uploader.py
import os
import config
from utils import logger, human_delay, retry, wait_presence, wait_clickable, scroll_into_view
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def navigate_to_upload(driver) -> None:
    logger.info(f"Navigating to {config.UPLOAD_URL}")
    driver.get(config.UPLOAD_URL)
    human_delay()
    if "upload" not in driver.current_url.lower():
        raise Exception("Failed to reach the upload page.")

@retry(max_attempts=config.RETRY_ATTEMPTS, delay=config.RETRY_DELAY)
def upload_batch(driver, batch_files: list[str]) -> None:
    logger.info(f"Uploading {len(batch_files)} files...")
    
    # 1. Find the hidden file input
    # Usually input[type=file] is used. We can interact with it via send_keys if it's attached.
    file_input = wait_presence(driver, By.CSS_SELECTOR, "input[type='file']")
    
    # 2. Make it visible if Selenium complains, but usually send_keys works on hidden inputs.
    driver.execute_script("arguments[0].style.display = 'block';", file_input)
    
    # 3. Send all paths joined by \n
    file_paths = "\n".join([os.path.abspath(f) for f in batch_files])
    file_input.send_keys(file_paths)
    logger.info("Files injected into input. Waiting for processing...")
    
    # 4. Wait for up to 90 seconds for all green checkmark indicators
    # We will look for an element that represents a successful upload for EACH file.
    # Docsity normally adds a generic 'success' class to the file cards or shows a checkmark icon.
    # TODO: verify selector for the uploaded green checkmark.
    wait = WebDriverWait(driver, 90)
    try:
        # Wait up to 90 seconds for all accordion forms (Step 1) to appear
        success_selector = "//div[contains(text(), 'Step 1')]"
        wait.until(lambda d: len(d.find_elements(By.XPATH, success_selector)) >= len(batch_files))
        logger.info("All files processed and accordion forms are ready.")
    except Exception as e:
        logger.warning(f"Warning: Did not clearly detect all {len(batch_files)} accordion forms within 90s, continuing anyway... {e}")
        
    human_delay(3, 5)

@retry(max_attempts=config.RETRY_ATTEMPTS, delay=config.RETRY_DELAY)
def confirm_batch(driver) -> None:
    from utils import screenshot
    logger.info("Confirming batch (Authorship Checkbox)...")
    
    # Wait 3 seconds before touching anything
    human_delay(3, 3)
    
    # 1. Tick authorship checkbox
    try:
        checkbox = driver.find_elements(By.XPATH, "//input[@type='checkbox']")
        if not checkbox:
            checkbox = driver.find_elements(By.XPATH, "(//input[@type='checkbox'])[1]")
        
        if checkbox:
            driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", checkbox[0])
            driver.execute_script("arguments[0].click();", checkbox[0])
            logger.info("Ticked authorship checkbox.")
        else:
            logger.warning("Could not find any checkbox on the confirmation page.")
    except Exception as e:
        logger.warning(f"Error ticking authorship checkbox: {e}")
        
    # Wait 2 seconds
    human_delay(2, 2)
    
    # 2. Click Next button
    try:
        next_btn = driver.find_elements(By.XPATH, "//button[normalize-space()='Next']")
        if not next_btn:
            next_btn = driver.find_elements(By.XPATH, "//button[contains(@class,'next') or contains(@class,'Next')]")
            
        if next_btn:
            driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", next_btn[-1])
            driver.execute_script("arguments[0].click();", next_btn[-1])
            logger.info("Clicked Next on confirmation page.")
        else:
            logger.warning("Could not find Next button on the confirmation page.")
    except Exception as e:
        logger.warning(f"Error clicking Next button: {e}")
        
    # Wait 3 seconds
    human_delay(3, 3)
    
    # 3. Take screenshot
    screenshot(driver, "after_confirm_batch_next")


