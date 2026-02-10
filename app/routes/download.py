import os
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app.routes.upload import tasks

router = APIRouter()


@router.get("/download/{task_id}")
async def download_notebook(task_id: str):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found.")

    task = tasks[task_id]
    if task["status"] != "completed" or not task["notebook_path"]:
        raise HTTPException(status_code=400, detail="Notebook not ready yet.")

    if not os.path.exists(task["notebook_path"]):
        raise HTTPException(status_code=404, detail="Notebook file not found.")

    filename = os.path.basename(task["notebook_path"])
    return FileResponse(
        path=task["notebook_path"],
        filename=filename,
        media_type="application/x-ipynb+json",
    )
