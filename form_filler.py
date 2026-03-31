# form_filler.py
import config
from utils import logger, human_delay, human_type, retry, wait_presence, wait_clickable, scroll_into_view
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.keys import Keys

@retry(max_attempts=config.RETRY_ATTEMPTS, delay=config.RETRY_DELAY)
def fill_form(driver, extracted_title: str, file_index: int, file_path: str) -> None:
    import os
    filename = os.path.basename(file_path)
    logger.info(f"--- Filling Accordion for {filename} -> Title [{extracted_title[:40]}...]")
    
    wait = WebDriverWait(driver, 15)
    
    def get_visible(xpath: str):
        elements = driver.find_elements(By.XPATH, xpath)
        for el in elements:
            if el.is_displayed():
                return el
        raise Exception(f"No visible element matched {xpath}")

    # 1. Expand Card if needed
    try:
        file_header = get_visible(f"//p[contains(text(), '{filename}')]")
        scroll_into_view(driver, file_header)
        file_header.click()
        human_delay(1, 2)
    except Exception:
        pass
    
    # ==========================
    # STEP 1: Publish, Univ, Year
    # ==========================
    logger.info("Filling Step 1")
    try:
        share_btn = get_visible("//p[text()='Share document']/ancestor::div[contains(@class, 'cMFxlv')] | //img[contains(@alt, 'document-free')]/ancestor::div[1]")
        share_btn.click()
    except Exception:
        pass

    try:
        uni_type = get_visible("//p[text()='University']/ancestor::div[contains(@class, 'cMFxlv')] | //img[contains(@alt, 'university-icon')]/ancestor::div[1]")
        uni_type.click()
    except Exception:
        pass

    try:
        year_btn = get_visible("//button[@id='year-toggle-button'] | //div[contains(., 'Academic Year')]/following-sibling::div//button")
        scroll_into_view(driver, year_btn)
        year_btn.click()
        human_delay(0.5, 1)
        year_opt = wait_clickable(driver, By.XPATH, f"//li[contains(., '{config.ACADEMIC_YEAR}')] | //span[contains(text(), '{config.ACADEMIC_YEAR}')]")
        year_opt.click()
    except Exception as e:
        logger.warning(f"Could not set academic year: {e}")

    try:
        next_btn = get_visible("//button[.//span[contains(text(), 'Next')]] | //button[contains(text(), 'Next')] | //button[@type='submit']")
        scroll_into_view(driver, next_btn)
        driver.execute_script("arguments[0].click();", next_btn)
        human_delay(1, 2)
    except Exception as e:
        raise Exception(f"Failed to click Next on Step 1: {e}")

    # ==========================
    # STEP 2: Subject, Type, Typology
    # ==========================
    logger.info("Filling Step 2")
    try:
        subject_input = get_visible("//input[contains(@id, 'downshift')] | //input[@type='text']")
        scroll_into_view(driver, subject_input)
        subject_input.clear()
        human_type(subject_input, config.COURSE)
        human_delay(1, 2)
        suggestion = wait_clickable(driver, By.XPATH, "//ul[contains(@id, 'downshift')]/li[1] | //ul[@role='listbox']/li[1]")
        suggestion.click()
        human_delay(0.5, 1)
    except Exception as e:
        logger.warning(f"Failed to set Subject: {e}")

    try:
        type_btn = get_visible("//button[@id='type-toggle-button'] | //label[contains(., 'What type of document')]/following-sibling::div//button")
        scroll_into_view(driver, type_btn)
        type_btn.click()
        human_delay(0.5, 1)
        type_opt = wait_clickable(driver, By.XPATH, f"//li[contains(., '{config.DOCUMENT_TYPE_DROPDOWN}')] | //div[contains(text(), '{config.DOCUMENT_TYPE_DROPDOWN}')]")
        type_opt.click()
        human_delay(0.5, 1)
    except Exception as e:
        logger.warning(f"Failed to set Document Type: {e}")

    try:
        radio_opt = get_visible(f"//span[text()='{config.TYPOLOGY_RADIO}']/preceding-sibling::input | //label[contains(text(), '{config.TYPOLOGY_RADIO}')]")
        scroll_into_view(driver, radio_opt)
        driver.execute_script("arguments[0].click();", radio_opt)
        human_delay(0.5, 1)
    except Exception as e:
        logger.warning(f"Failed to select Typology Radio: {e}")

    try:
        next_btn2 = get_visible("//button[.//span[contains(text(), 'Next')]] | //button[contains(text(), 'Next')] | //button[@type='submit']")
        scroll_into_view(driver, next_btn2)
        driver.execute_script("arguments[0].click();", next_btn2)
        human_delay(1, 2)
    except Exception as e:
        raise Exception(f"Failed to click Next on Step 2: {e}")

    # ==========================
    # STEP 3: Title, Description
    # ==========================
    logger.info("Filling Step 3")
    try:
        title_input = get_visible("//input[@name='title'] | //label[contains(., 'title')]/following-sibling::div//input | //input[@type='text']")
        scroll_into_view(driver, title_input)
        title_input.clear()
        human_type(title_input, extracted_title)
        
        desc_input = get_visible("//textarea[@name='description'] | //textarea")
        scroll_into_view(driver, desc_input)
        desc_input.clear()
        full_desc = f"{extracted_title}\n\n{extracted_title}"
        human_type(desc_input, full_desc)
    except Exception as e:
        logger.warning(f"Failed to set Title/Description: {e}")

    try:
        upload_btn = get_visible("//button[.//span[text()='Upload'] or text()='Upload'] | //button[contains(@class, 'upload')] | //button[@type='submit']")
        scroll_into_view(driver, upload_btn)
        human_delay(0.5, 1)
        driver.execute_script("arguments[0].click();", upload_btn)
        logger.info(f"Clicked Upload for {filename}")
        human_delay(3, 5)
    except Exception as e:
        raise Exception(f"Failed to click Upload on Step 3: {e}")
