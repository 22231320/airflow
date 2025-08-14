#!/usr/bin/env python3
"""
Ad Performance Analysis System
Startup script for the Flask application
"""

import os
import sys
from pathlib import Path

# Add the current directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

# Import after path setup
from main import app

if __name__ == '__main__':
    # Create necessary directories
    os.makedirs('logs', exist_ok=True)
    os.makedirs('data/uploads', exist_ok=True)
    os.makedirs('data/processed', exist_ok=True)
    os.makedirs('data/exports', exist_ok=True)
    os.makedirs('data/alerts', exist_ok=True)
    
    print("🚀 Starting Ad Performance Analysis System...")
    print("📊 Dashboard available at: http://localhost:5000")
    print("📋 Upload your Google Ad Manager CSV files to get started!")
    print("🔧 Configuration can be modified in config/config.yaml")
    print("-" * 60)
    
    # Run the Flask application
    app.run(
        debug=True, 
        host='0.0.0.0', 
        port=5000,
        threaded=True
    )