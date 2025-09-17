#!/usr/bin/env python3
"""
Enhanced Google Cloud Storage File Manager
Run this script to start the enhanced Streamlit GUI with all new features.
"""

import subprocess
import sys
import os

def check_dependencies():
    """Check if required dependencies are installed."""
    try:
        import streamlit
        import pandas
        import PIL
        from google.cloud import storage
        from dotenv import load_dotenv
        print("✅ All dependencies are installed!")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Please install dependencies with: pip install -r requirements.txt")
        return False

def check_env_file():
    """Check if .env file exists."""
    if not os.path.exists('.env'):
        print("❌ .env file not found!")
        print("Please create a .env file with your Google Cloud credentials.")
        return False
    print("✅ .env file found!")
    return True

def main():
    """Main function to run the enhanced GUI."""
    print("🚀 Starting Enhanced Google Cloud Storage File Manager...")
    print("=" * 60)
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Check .env file
    if not check_env_file():
        sys.exit(1)
    
    print("=" * 60)
    print("🎉 All checks passed! Starting the application...")
    print("📱 The GUI will open in your default web browser.")
    print("🔗 If it doesn't open automatically, go to: http://localhost:8501")
    print("=" * 60)
    
    # Run streamlit
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "main-gui.py",
            "--server.port", "8501",
            "--server.address", "localhost"
        ])
    except KeyboardInterrupt:
        print("\n👋 Application stopped by user.")
    except Exception as e:
        print(f"❌ Error running application: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
