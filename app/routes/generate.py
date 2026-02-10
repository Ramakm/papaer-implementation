import os
import asyncio
import json
from fastapi import APIRouter, HTTPException
from sse_starlette.sse import EventSourceResponse
from google import genai

from app.routes.upload import tasks
from app.services.gemini_service import upload_pdf_to_gemini, generate_implementation
from app.services.notebook_service import parse_gemini_response, build_notebook, save_notebook

router = APIRouter()


@router.get("/generate/{task_id}")
async def generate_notebook(task_id: str):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found.")

    task = tasks[task_id]
    if task["status"] not in ("uploaded", "error"):
        raise HTTPException(status_code=400, detail="Task already in progress or completed.")

    async def event_stream():
        try:
            # Stage 1: Uploading PDF to Gemini
            task["status"] = "processing"
            task["progress"] = 10
            task["message"] = "Uploading PDF to Gemini..."
            yield {"event": "progress", "data": json.dumps({"progress": 10, "message": task["message"]})}

            client = genai.Client(api_key=task["api_key"])

            # Run blocking upload in thread pool
            uploaded_file = await asyncio.to_thread(
                upload_pdf_to_gemini, client, task["pdf_path"]
            )

            # Stage 2: Generating implementation
            task["progress"] = 30
            task["message"] = "Generating implementation with Gemini..."
            yield {"event": "progress", "data": json.dumps({"progress": 30, "message": task["message"]})}

            response_text = await asyncio.to_thread(
                generate_implementation, client, uploaded_file
            )

            # Stage 3: Parsing response
            task["progress"] = 60
            task["message"] = "Parsing response into notebook cells..."
            yield {"event": "progress", "data": json.dumps({"progress": 60, "message": task["message"]})}

            cells = parse_gemini_response(response_text)

            # Stage 4: Building notebook
            task["progress"] = 90
            task["message"] = "Building Jupyter notebook..."
            yield {"event": "progress", "data": json.dumps({"progress": 90, "message": task["message"]})}

            nb = build_notebook(cells)
            notebook_filename = os.path.splitext(task["pdf_filename"])[0] + "_implementation.ipynb"
            notebook_path = os.path.join(os.path.dirname(task["pdf_path"]), notebook_filename)
            save_notebook(nb, notebook_path)

            # Stage 5: Done
            task["progress"] = 100
            task["message"] = "Notebook ready for download!"
            task["status"] = "completed"
            task["notebook_path"] = notebook_path
            # Clear API key from memory after use
            task["api_key"] = None
            yield {"event": "progress", "data": json.dumps({"progress": 100, "message": task["message"]})}
            yield {"event": "complete", "data": json.dumps({"task_id": task_id})}

        except Exception as e:
            task["status"] = "error"
            task["error"] = str(e)
            task["progress"] = 0
            task["message"] = f"Error: {str(e)}"
            # Clear API key on error too
            task["api_key"] = None
            yield {"event": "error", "data": json.dumps({"message": str(e)})}

    return EventSourceResponse(event_stream())
