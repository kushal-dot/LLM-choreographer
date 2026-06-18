#!/usr/bin/env python3
"""
Quick launcher script for LLM Choreographer
"""
import os
import subprocess
import sys

print("🎭 LLM Choreographer - Simple Edition")
print("=" * 50)

# Check if Python is available
print("\n✓ Python is ready")

# Check and install dependencies
print("\n📦 Checking dependencies...")
try:
    import flask
    print("✓ Flask is installed")
except ImportError:
    print("Installing Flask...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])

print("\n" + "=" * 50)
print("🚀 Starting server...\n")
print("📍 Open your browser at: http://localhost:5000")
print("🛑 Press Ctrl+C to stop\n")
print("=" * 50 + "\n")

# Run Flask app
os.system("python app.py")
