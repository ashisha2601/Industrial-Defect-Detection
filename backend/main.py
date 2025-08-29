from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os
from dotenv import load_dotenv

from database.mongodb import init_mongodb
from routes import auth, customers, defects, uploads, history
from config.settings import get_settings
from services.ml_service import initialize_ml_service

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="Defect AI API",
    description="Industrial Defect Detection API with FastAPI and MongoDB",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # React frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for uploaded images
os.makedirs("uploads", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize database connection and ML service on startup"""
    await init_mongodb()
    await initialize_ml_service()
    print("🚀 FastAPI server started with MongoDB connection and ML service")

# Health check endpoint
@app.get("/")
async def root():
    return {
        "message": "Defect AI API is running!",
        "version": "1.0.0",
        "status": "healthy"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "database": "connected"}

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(customers.router, prefix="/api/customers", tags=["Customers"])
app.include_router(defects.router, prefix="/api/defects", tags=["Defects"])
app.include_router(uploads.router, prefix="/api/uploads", tags=["File Uploads"])
app.include_router(history.router, prefix="/api/history", tags=["History"])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    ) 