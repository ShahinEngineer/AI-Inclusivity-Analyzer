#!/usr/bin/env python3
"""
Production runner for Inclusivity Analyzer API
"""

import uvicorn
import os
from dotenv import load_dotenv
from src.utils.config_loader import ConfigLoader

# Load environment variables
load_dotenv()

if __name__ == "__main__":
    config = ConfigLoader.load_config()

    print("🚀 Starting Inclusivity Analyzer API (Production)")
    print(f"📍 Host: {config['app']['host']}")
    print(f"📍 Port: {config['app']['port']}")
    print(f"🔧 Debug: {config['app']['debug']}")
    print("📚 API Documentation: http://localhost:8000/api/docs")
    print("🔍 Health Check: http://localhost:8000/api/health")

    uvicorn.run(
        "src.main:app",
        host=config['app']['host'],
        port=config['app']['port'],
        reload=config['app']['debug'],
        log_level="info",
        workers=1
    )