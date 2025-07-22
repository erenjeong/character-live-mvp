#!/usr/bin/env python
"""
Character Live MVP - Main entry point
Run with: python main.py or uv run main.py
"""

import sys
import os

# Add src to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    import uvicorn
    from src.core.config import settings
    
    print(f"Starting {settings.app_name} on {settings.api_host}:{settings.api_port}")
    print(f"Environment: {settings.app_env}")
    print(f"Debug mode: {settings.debug}")
    
    uvicorn.run(
        "src.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.is_development,
        log_level=settings.log_level.lower(),
    )
