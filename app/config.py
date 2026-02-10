import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMP_DIR = os.path.join(BASE_DIR, "temp")
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB
GEMINI_MODEL = "gemini-2.0-flash"
GEMINI_TEMPERATURE = 0.2
CLEANUP_INTERVAL_SECONDS = 600  # 10 minutes
CLEANUP_MAX_AGE_SECONDS = 3600  # 1 hour

os.makedirs(TEMP_DIR, exist_ok=True)
