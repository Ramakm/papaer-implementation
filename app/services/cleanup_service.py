import os
import shutil
import time
import asyncio

from app.config import TEMP_DIR, CLEANUP_INTERVAL_SECONDS, CLEANUP_MAX_AGE_SECONDS


async def start_cleanup_task():
    """Periodically delete temp directories older than CLEANUP_MAX_AGE_SECONDS."""
    while True:
        await asyncio.sleep(CLEANUP_INTERVAL_SECONDS)
        try:
            cleanup_old_files()
        except Exception:
            pass


def cleanup_old_files():
    """Remove task directories older than the max age."""
    now = time.time()
    if not os.path.exists(TEMP_DIR):
        return

    for entry in os.scandir(TEMP_DIR):
        if entry.is_dir():
            age = now - entry.stat().st_mtime
            if age > CLEANUP_MAX_AGE_SECONDS:
                shutil.rmtree(entry.path, ignore_errors=True)
