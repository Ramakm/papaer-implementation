import asyncio
import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.routes import upload, generate, download
from app.services.cleanup_service import start_cleanup_task

app = FastAPI(title="Paper Implementation Generator")

app.include_router(upload.router, prefix="/api")
app.include_router(generate.router, prefix="/api")
app.include_router(download.router, prefix="/api")

app.mount("/", StaticFiles(directory="static", html=True), name="static")


@app.on_event("startup")
async def on_startup():
    asyncio.create_task(start_cleanup_task())


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
