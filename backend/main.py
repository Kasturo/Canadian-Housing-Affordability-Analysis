from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
import uvicorn
import sys
from pathlib import Path
import os

backend_path = Path(__file__).parent
sys.path.insert(0, str(backend_path))

from api.routes import router
from database.db import init_db

app = FastAPI(
    title="Canadian Housing Affordability Analysis API",
    description="API for analyzing CMHC housing data with statistical analysis and visualizations",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount API routes first
app.include_router(router, prefix="/api")

@app.get("/health")
async def health():
    return {"status": "healthy"}

# Serve frontend build if it exists (for production Docker container)
frontend_build_path = Path(__file__).parent.parent / "frontend" / "build"
if frontend_build_path.exists():
    # Mount static files
    app.mount("/static", StaticFiles(directory=str(frontend_build_path / "static")), name="static")
    
    # Serve index.html for all other routes (SPA routing)
    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        file_path = frontend_build_path / full_path
        if file_path.is_file():
            return FileResponse(file_path)
        return FileResponse(frontend_build_path / "index.html")

@app.on_event("startup")
async def startup_event():
    # Initialize database
    print("\nInitializing database...")
    init_db()
    print("Database initialized successfully!")
    
    print("\n" + "="*60)
    print("Housing Affordability Analysis Application")
    print("="*60)
    print(f" Server started successfully!")
    print(f"")
    print(f" Frontend:  http://localhost:8000")
    print(f" API:       http://localhost:8000/api")
    print(f" API Docs:  http://localhost:8000/docs")
    print(f"  Health:    http://localhost:8000/health")
    print("="*60 + "\n")

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
