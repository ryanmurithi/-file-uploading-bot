# main.py
import argparse
import os
import sys
import time
import getpass
from pathlib import Path
import undetected_chromedriver as uc

import config
from utils import logger, human_delay
from title_extractor import preprocess_files
from auth import ensure_logged_in
from uploader import navigate_to_upload, upload_batch, confirm_batch
from form_filler import fill_form

def create_driver(headless: bool = False):
    """Create an undetected-chromedriver instance."""
    # Delete cached bad ChromeDriver
    app_data = os.getenv("APPDATA")
    if app_data:
        uc_appdata = os.path.join(app_data, "undetected_chromedriver", "undetected_chromedriver.exe")
        if os.path.exists(uc_appdata):
            try:
                os.remove(uc_appdata)
                logger.info(f"Deleted cached undetected_chromedriver at {uc_appdata}")
            except Exception as e:
                logger.warning(f"Failed to delete cached UC driver: {e}")

    options = uc.ChromeOptions()
    if headless:
        options.add_argument("--headless=new")
    
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1400,900")
    options.add_argument("--start-maximized")

    driver = uc.Chrome(options=options, version_main=146)
    
    logger.info("Chrome WebDriver started. Waiting 5s for full initialization...")
    time.sleep(5)

    driver.set_page_load_timeout(config.PAGE_LOAD_TIMEOUT)
    return driver

def load_files(folder: str) -> list[str]:
    """Load DOCX/PDF files, sorted alphabetically."""
    folder_path = Path(folder)
    if not folder_path.exists():
        logger.error(f"Folder not found: {folder_path.absolute()}")
        return []

    files = sorted([
        str(folder_path / f) for f in os.listdir(folder_path)
        if f.lower().endswith((".pdf", ".docx"))
    ])
    
    logger.info(f"Found {len(files)} DOCX/PDF files in {folder_path}")
    return files

def run(args: argparse.Namespace) -> None:
    print("\n--- Docsity Uploader Bot ---")
    email = input("Docsity Email: ").strip()
    password = getpass.getpass("Docsity Password: ")
    if not email or not password:
        logger.error("Email and password are required. Exiting.")
        return

    all_files = load_files(args.docs_folder)
    if not all_files:
        logger.error("No files to process. Exiting.")
        return

    # Extract all titles upfront
    titles_dict = preprocess_files(all_files)

    # Apply Limits
    limit = min(args.daily_limit, len(all_files))
    all_files = all_files[:limit]
    
    start_index = args.start_from
    if start_index > 0:
        all_files = all_files[start_index:]
        logger.info(f"Resuming from file index {start_index} (--start-from {start_index})")

    batches = [
        all_files[i:i + config.BATCH_SIZE]
        for i in range(0, len(all_files), config.BATCH_SIZE)
    ]
    total_batches = len(batches)

    if args.batch_only is not None:
        batch_n = args.batch_only - 1
        if batch_n < 0 or batch_n >= total_batches:
            logger.error(f"--batch-only {args.batch_only} is out of range.")
            return
        batches = [batches[batch_n]]
        start_index += batch_n * config.BATCH_SIZE

    if args.dry_run:
        logger.info("=== DRY RUN MODE: No submissions ===")
        for bi, batch in enumerate(batches):
            logger.info(f"[Batch {bi+1}]: {len(batch)} files")
            for fi, fpath in enumerate(batch):
                logger.info(f"  Item: {os.path.basename(fpath)}")
                logger.info(f"  Extracted Title: {titles_dict[fpath]}")
        return

    driver = create_driver(headless=args.headless)
    
    try:
        ensure_logged_in(driver, email, password)
        
        for batch_num, batch_files in enumerate(batches, start=1):
            real_batch_num = args.batch_only or (batch_num + (start_index // config.BATCH_SIZE))
            logger.info(f"\n═══ PROCESSING BATCH {real_batch_num}/{total_batches} ═══")
            
            navigate_to_upload(driver)
            upload_batch(driver, batch_files)
            confirm_batch(driver)
            
            for file_index, file_path in enumerate(batch_files, start=1):
                extracted_title = titles_dict[file_path]
                logger.info(f"Processing File {file_index}/{len(batch_files)}: {os.path.basename(file_path)}")
                fill_form(driver, extracted_title, file_index, file_path)
                
            human_delay(3, 6)
            
        logger.info("ALL DONE.")
        
    except KeyboardInterrupt:
        logger.warning("Interrupted by user. Exiting...")
    except Exception as e:
        logger.critical(f"Fatal run error: {e}", exc_info=True)
    finally:
        driver.quit()
        logger.info("WebDriver closed.")

def parse_args():
    parser = argparse.ArgumentParser(description="Docsity Docs Auto-Uploader")
    parser.add_argument("--headless", action="store_true", help="Run Chrome headless")
    parser.add_argument("--start-from", type=int, default=0, help="Resume from file index (0-based)")
    parser.add_argument("--batch-only", type=int, default=None, help="Run only specific batch (1-based)")
    parser.add_argument("--dry-run", action="store_true", help="Simulate run without submissions")
    parser.add_argument("--docs-folder", type=str, default=config.DOCS_FOLDER, help="Docs folder path")
    parser.add_argument("--daily-limit", type=int, default=config.DAILY_LIMIT, help="Max files to process")
    return parser.parse_args()

if __name__ == "__main__":
    run(parse_args())
