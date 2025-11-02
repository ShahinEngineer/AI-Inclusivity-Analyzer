"""
FastAPI application for LLM-powered Inclusivity Analyzer
Production-ready with React frontend support
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import logging
import os
from datetime import datetime

from src.api.routes import router as api_router
from src.utils.config_loader import ConfigLoader

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Inclusivity Analyzer API",
    description="LLM-powered tool for analyzing meeting inclusivity and detecting bias patterns",
    version="2.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# Load configuration
config = ConfigLoader.load_config()

# CORS middleware for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=config['api']['cors_origins'],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router, prefix="/api/v1")

# Health check endpoint
@app.get("/api/health")
async def health_check():
    """Health check endpoint for load balancers and monitoring"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "2.0.0",
        "service": "inclusivity-analyzer"
    }

# Serve static files
app.mount("/", StaticFiles(directory="static", html=True), name="static")

@app.on_event("startup")
async def startup_event():
    """Initialize application on startup"""
    logger.info("Starting Inclusivity Analyzer API")
    logger.info(f"Environment: {'development' if config['app']['debug'] else 'production'}")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down Inclusivity Analyzer API")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.main:app",
        host=config['app']['host'],
        port=config['app']['port'],
        reload=config['app']['debug'],
        log_level="info"
    )