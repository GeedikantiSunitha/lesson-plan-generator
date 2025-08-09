#!/usr/bin/env python3
"""
Setup script for Engineering Lesson Plan Generator
"""

import os
import sys
import subprocess
import platform
from pathlib import Path

def print_banner():
    """Print setup banner"""
    print("=" * 60)
    print("🏗️  Engineering Lesson Plan Generator - Setup")
    print("=" * 60)
    print()

def check_python_version():
    """Check if Python version is compatible"""
    print("🔍 Checking Python version...")
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8 or higher is required!")
        print(f"   Current version: {version.major}.{version.minor}.{version.micro}")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} - Compatible")
    return True

def install_python_dependencies():
    """Install Python dependencies from requirements.txt"""
    print("\n📦 Installing Python dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Python dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install Python dependencies: {e}")
        return False

def create_directories():
    """Create necessary directories"""
    print("\n📁 Creating directories...")
    directories = ["uploads", "outputs", "templates"]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Created directory: {directory}")

def check_external_dependencies():
    """Check for external dependencies (Tesseract, Poppler)"""
    print("\n🔍 Checking external dependencies...")
    
    system = platform.system().lower()
    
    # Check Tesseract
    try:
        result = subprocess.run(["tesseract", "--version"], 
                              capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print("✅ Tesseract OCR found")
            tesseract_available = True
        else:
            print("⚠️  Tesseract OCR not found (optional)")
            tesseract_available = False
    except (subprocess.TimeoutExpired, FileNotFoundError):
        print("⚠️  Tesseract OCR not found (optional)")
        tesseract_available = False
    
    # Check Poppler
    try:
        if system == "windows":
            result = subprocess.run(["pdftoppm", "-h"], 
                                  capture_output=True, text=True, timeout=5)
        else:
            result = subprocess.run(["pdftoppm", "-h"], 
                                  capture_output=True, text=True, timeout=5)
        
        if result.returncode == 0:
            print("✅ Poppler found")
            poppler_available = True
        else:
            print("⚠️  Poppler not found (optional)")
            poppler_available = False
    except (subprocess.TimeoutExpired, FileNotFoundError):
        print("⚠️  Poppler not found (optional)")
        poppler_available = False
    
    return tesseract_available, poppler_available

def provide_installation_instructions():
    """Provide instructions for external dependencies"""
    print("\n📋 External Dependencies Installation Instructions:")
    print("-" * 50)
    
    system = platform.system().lower()
    
    if system == "windows":
        print("\n🔧 For Windows:")
        print("1. Tesseract OCR:")
        print("   - Download from: https://github.com/UB-Mannheim/tesseract/wiki")
        print("   - Install to: C:\\Program Files\\Tesseract-OCR\\")
        print("   - Add to PATH: C:\\Program Files\\Tesseract-OCR\\")
        print("\n2. Poppler:")
        print("   - Download from: https://github.com/oschwartz10612/poppler-windows/releases")
        print("   - Extract to: C:\\poppler\\")
        print("   - Add to PATH: C:\\poppler\\bin\\")
    
    elif system == "linux":
        print("\n🔧 For Linux:")
        print("Ubuntu/Debian:")
        print("   sudo apt-get install tesseract-ocr poppler-utils")
        print("\nCentOS/RHEL:")
        print("   sudo yum install tesseract poppler-utils")
    
    elif system == "darwin":
        print("\n🔧 For macOS:")
        print("Using Homebrew:")
        print("   brew install tesseract poppler")
    
    print("\n💡 Note: External dependencies are optional but recommended for better PDF processing")

def test_installation():
    """Test the installation"""
    print("\n🧪 Testing installation...")
    try:
        # Test imports
        import fitz
        import pytesseract
        from pdf2image import convert_from_path
        import pandas as pd
        from flask import Flask
        print("✅ All Python modules imported successfully")
        
        # Test lesson plan generator
        from lesson_plan_generator import LessonPlanGenerator
        generator = LessonPlanGenerator()
        print("✅ Lesson plan generator initialized successfully")
        
        # Test sample generation
        df = generator.create_sample_lesson_plan("Computer Science")
        print(f"✅ Sample lesson plan generated with {len(df)} topics")
        
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

def main():
    """Main setup function"""
    print_banner()
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Install Python dependencies
    if not install_python_dependencies():
        print("\n❌ Setup failed! Please check the error messages above.")
        sys.exit(1)
    
    # Create directories
    create_directories()
    
    # Check external dependencies
    tesseract_available, poppler_available = check_external_dependencies()
    
    # Provide installation instructions if needed
    if not tesseract_available or not poppler_available:
        provide_installation_instructions()
    
    # Test installation
    if test_installation():
        print("\n🎉 Setup completed successfully!")
        print("\n🚀 To start the application:")
        print("   python app.py")
        print("\n🌐 Then open your browser and navigate to: http://localhost:5000")
    else:
        print("\n❌ Setup completed with errors. Please check the issues above.")
        sys.exit(1)

if __name__ == "__main__":
    main()
