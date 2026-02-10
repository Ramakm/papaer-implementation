import os
import uuid
import aiofiles
from fastapi import APIRouter, UploadFile, File, Form, HTTPException

from app.config import TEMP_DIR, MAX_FILE_SIZE

router = APIRouter()

# In-memory task store
tasks: dict = {}


@router.post("/upload")
async def upload_pdf(file: UploadFile = File(...), api_key: str = Form(...)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted.")

    if not api_key.strip():
        raise HTTPException(status_code=400, detail="API key is required.")

    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File exceeds 50 MB limit.")

    task_id = uuid.uuid4().hex
    task_dir = os.path.join(TEMP_DIR, task_id)
    os.makedirs(task_dir, exist_ok=True)

    pdf_path = os.path.join(task_dir, file.filename)
    async with aiofiles.open(pdf_path, "wb") as f:
        await f.write(content)

    tasks[task_id] = {
        "status": "uploaded",
        "progress": 0,
        "message": "PDF uploaded successfully",
        "pdf_path": pdf_path,
        "pdf_filename": file.filename,
        "api_key": api_key.strip(),
        "notebook_path": None,
        "error": None,
    }

    return {"task_id": task_id}
