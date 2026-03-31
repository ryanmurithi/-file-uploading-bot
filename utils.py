# utils.py
import logging
import random
import time
import os
import functools
from datetime import datetime
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    NoSuchElementException,
    TimeoutException,
    StaleElementReferenceException,
    WebDriverException,
    ElementNotInteractableException,
    ElementClickInterceptedException
)
import config

# Setup logging
os.makedirs("logs", exist_ok=True)
session_log_path = f"logs/session_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"

# We use standard logging formatting
log_format = "[%(asctime)s] %(levelname)s | %(message)s"
date_format = "%Y-%m-%d %H:%M:%S"

logger = logging.getLogger("DocsityBot")
logger.setLevel(logging.INFO)

file_handler = logging.FileHandler(session_log_path, encoding='utf-8')
file_handler.setFormatter(logging.Formatter(log_format, datefmt=date_format))

stream_handler = logging.StreamHandler()
stream_handler.setFormatter(logging.Formatter(log_format, datefmt=date_format))

logger.addHandler(file_handler)
logger.addHandler(stream_handler)

# --- Human Simulation ---
def human_delay(min_s: float = 2.0, max_s: float = 5.0) -> None:
    """Pause execution between major actions."""
    delay = random.uniform(min_s, max_s)
    time.sleep(delay)

def human_type(element, text: str) -> None:
    """Type character by character to simulate human typing."""
    for char in text:
        element.send_keys(char)
        time.sleep(random.uniform(0.04, 0.13))

def scroll_into_view(driver, element) -> None:
    """Scrolls the specific element into view."""
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
    time.sleep(random.uniform(0.5, 1.5))

def screenshot(driver, name: str) -> str:
    """Take a screenshot of the current page, saved to logs/."""
    os.makedirs("logs", exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = f"logs/{name}_{timestamp}.png"
    try:
        driver.save_screenshot(filepath)
        logger.info(f"Screenshot saved: {filepath}")
    except Exception as e:
        logger.error(f"Failed to save screenshot {filepath}: {e}")
    return filepath

# --- Explicit Waits ---
def wait_visible(driver, by, locator, timeout=None):
    if timeout is None: timeout = config.ELEMENT_TIMEOUT
    return WebDriverWait(driver, timeout).until(EC.visibility_of_element_located((by, locator)))

def wait_clickable(driver, by, locator, timeout=None):
    if timeout is None: timeout = config.ELEMENT_TIMEOUT
    return WebDriverWait(driver, timeout).until(EC.element_to_be_clickable((by, locator)))

def wait_presence(driver, by, locator, timeout=None):
    if timeout is None: timeout = config.ELEMENT_TIMEOUT
    return WebDriverWait(driver, timeout).until(EC.presence_of_element_located((by, locator)))

def wait_gone(driver, by, locator, timeout=None):
    if timeout is None: timeout = config.ELEMENT_TIMEOUT
    return WebDriverWait(driver, timeout).until(EC.invisibility_of_element_located((by, locator)))

# --- Retry Decorator ---
def retry(max_attempts=3, delay=5):
    """Retry execution of a function catching generic Selenium exceptions."""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # If the first argument is driver, extract it for screenshots
            driver = args[0] if (args and hasattr(args[0], 'save_screenshot')) else None
            
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except (NoSuchElementException, TimeoutException, StaleElementReferenceException, 
                        WebDriverException, ElementNotInteractableException, ElementClickInterceptedException) as exc:
                    logger.warning(f"Attempt {attempt}/{max_attempts} failed for {func.__name__}: {type(exc).__name__} - {exc}")
                    if attempt == max_attempts:
                        logger.error(f"Function {func.__name__} definitively failed after {max_attempts} attempts.")
                        if driver:
                            screenshot(driver, f"retry_fail_{func.__name__}")
                        raise exc
                    logger.info(f"Retrying in {delay} seconds...")
                    time.sleep(delay)
        return wrapper
    return decorator
