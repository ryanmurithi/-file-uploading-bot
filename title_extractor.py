# title_extractor.py
import os
import re
from docx import Document
from utils import logger

def extract_title(file_path: str) -> str:
    """
    Extract title from a DOCX file.
    Reads paragraphs, concatenates until "success guaranteed".
    If not DOCX or phrase not found, fall back as per spec.
    """
    filename = os.path.basename(file_path)
    base_name = os.path.splitext(filename)[0]
    
    if not file_path.lower().endswith('.docx'):
        title = base_name.strip()
        logger.info(f"Extracted title (PDF/Non-DOCX fallback) [\"{filename}\"]: {title[:60]}...")
        return title[:90]

    try:
        doc = Document(file_path)
        combined_text = []
        found_phrase = False
        
        for para in doc.paragraphs:
            text = para.text.strip()
            if not text:
                continue
            
            combined_text.append(text)
            
            if "success guaranteed" in text.lower():
                found_phrase = True
                break
                
        if found_phrase:
            final_string = " ".join(combined_text)
            final_string = re.sub(r'\s+', ' ', final_string).strip()
            
            # Truncate to 90 chars silently
            if len(final_string) > 90:
                logger.warning(f"Title truncated from {len(final_string)} to 90 chars for {filename}")
            
            title = final_string[:90]
            logger.info(f"Extracted title (Success match) [\"{filename}\"]: {title}")
            return title
        
        # Fallback to first non-empty paragraph
        for para in doc.paragraphs:
            text = para.text.strip()
            if text:
                final_string = re.sub(r'\s+', ' ', text).strip()
                if len(final_string) > 90:
                    logger.warning(f"Title truncated from {len(final_string)} to 90 chars for {filename}")
                title = final_string[:90]
                logger.info(f"Extracted title (First paragraph fallback) [\"{filename}\"]: {title}")
                return title

    except Exception as e:
        logger.error(f"Error extracting from {filename}: {e}. Falling back to filename.")
    
    # Catch-all fallback
    title = base_name.strip()[:90]
    logger.info(f"Extracted title (Error fallback) [\"{filename}\"]: {title}")
    return title

def preprocess_files(files: list[str]) -> dict[str, str]:
    """Loop over files and extract titles as a dict."""
    logger.info(f"Extracting titles for {len(files)} files...")
    titles_dict = {}
    for fpath in files:
        titles_dict[fpath] = extract_title(fpath)
    return titles_dict
