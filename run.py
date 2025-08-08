#!/usr/bin/env python3
"""
Startup script for AI-Powered API Generator
"""

import uvicorn
import os
import sys
from pathlib import Path

# Add the current directory to Python path
sys.path.append(str(Path(__file__).parent))

from config import config

def main():
    """Main function to start the application"""
    print("🚀 Starting AI-Powered API Generator...")
    
    # Validate configuration
    if not config.validate():
        print("⚠️  Configuration validation failed. Please check your environment variables.")
        print("   Required variables:")
        print("   - GOOGLE_CLOUD_PROJECT")
        print("   - SECRET_KEY")
        print("   - GOOGLE_APPLICATION_CREDENTIALS (optional)")
    
    # Create necessary directories
    Path("storage/apis").mkdir(parents=True, exist_ok=True)
    Path("storage/docs").mkdir(parents=True, exist_ok=True)
    Path("templates").mkdir(exist_ok=True)
    Path("static").mkdir(exist_ok=True)
    
    print(f"📁 Storage directory: {config.STORAGE_DIR}")
    print(f"🌐 Server will be available at: http://{config.HOST}:{config.PORT}")
    print(f"🔧 Debug mode: {config.DEBUG}")
    
    # Start the server
    uvicorn.run(
        "main:app",
        host=config.HOST,
        port=config.PORT,
        reload=config.DEBUG,
        log_level="info" if config.DEBUG else "warning"
    )

if __name__ == "__main__":
    main()
