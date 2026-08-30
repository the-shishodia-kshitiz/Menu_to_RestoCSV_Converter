import sys
import asyncio

# Fix Playwright NotImplementedError on Windows with FastAPI/asyncio
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.api.endpoints import router as api_router
import os

app = FastAPI(title="AI Menu Converter")

app.include_router(api_router, prefix="/api")

# Create output and frontend dirs if they don't exist
os.makedirs("output", exist_ok=True)
os.makedirs("frontend", exist_ok=True)

# Mount output directory for downloading files
app.mount("/output", StaticFiles(directory="output"), name="output")
app.mount("/static", StaticFiles(directory="frontend"), name="static")

@app.get("/")
async def serve_index():
    return FileResponse("frontend/index.html")
