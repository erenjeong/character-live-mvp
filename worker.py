#!/usr/bin/env python
"""
Celery worker entry point
Run with: python worker.py or uv run python worker.py
"""

import sys
import os

# Add src to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    from src.core.celery_app import celery_app
    from src.core.config import settings
    
    print(f"Starting Celery worker for {settings.app_name}")
    print(f"Broker: {settings.celery_broker_url}")
    
    celery_app.worker_main()