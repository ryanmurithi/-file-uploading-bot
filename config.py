# config.py
import os

# ─── URL Constants ────────────────────────────────────────────────────────────
SITE_URL = "https://www.docsity.com/en/"
UPLOAD_URL = "https://www.docsity.com/en/documents/upload/"



# ─── File & Run Settings ──────────────────────────────────────────────────────
DOCS_FOLDER = os.getenv("DOCS_FOLDER", "./docs")
DAILY_LIMIT = int(os.getenv("DAILY_LIMIT", "40"))
BATCH_SIZE = int(os.getenv("BATCH_SIZE", "5"))

# ─── Metadata Formulation ─────────────────────────────────────────────────────
# NOTE: The university is left as default (pre-filled).
ACADEMIC_YEAR = os.getenv("ACADEMIC_YEAR", "2025/2026")
COURSE = os.getenv("COURSE", "Nursing")
DOCUMENT_TYPE_DROPDOWN = os.getenv("DOCUMENT_TYPE", "Exercises")
TYPOLOGY_RADIO = os.getenv("TYPOLOGY", "Exams")
PRICE_POINTS = os.getenv("PRICE_POINTS", "120")

# ─── Times & Retries ────────────────────────────────────────────────────────
PAGE_LOAD_TIMEOUT = int(os.getenv("PAGE_LOAD_TIMEOUT", "30"))
ELEMENT_TIMEOUT = int(os.getenv("ELEMENT_TIMEOUT", "20"))
RETRY_ATTEMPTS = int(os.getenv("RETRY_ATTEMPTS", "3"))
RETRY_DELAY = int(os.getenv("RETRY_DELAY", "5"))

# ─── Human Simulation Delays ──────────────────────────────────────────────────
MIN_DELAY = float(os.getenv("MIN_DELAY", "2.0"))
MAX_DELAY = float(os.getenv("MAX_DELAY", "5.0"))
