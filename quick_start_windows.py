#!/usr/bin/env python3
"""
Windows-Compatible Quick Start Script for Enhanced Face Verification System
This version excludes TensorFlow to avoid Windows Long Path issues
"""

import subprocess
import sys
import os
import json
from pathlib import Path

def print_banner():
    """Print the welcome banner"""
    print("=" * 60)
    print("🔐 Enhanced Face Verification System - Windows Quick Start")
    print("=" * 60)
    print("This script will help you set up the enhanced face verification system.")
    print("It will check dependencies, create configuration files, and guide you through startup.")
    print("Note: This Windows version uses lighter alternatives to TensorFlow.")
    print()

def check_python_version():
    """Check if Python version is compatible"""
    print("🔍 Running system compatibility check...")
    version = sys.version_info
    print(f"✅ Python version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8+ is required")
        return False
    return True

def check_dependencies():
    """Check which required packages are already installed"""
    print("\n📋 Checking dependencies...")
    
    required_packages = [
        'streamlit', 'pandas', 'numpy', 'plotly', 'PIL', 'opencv-python',
        'seaborn', 'matplotlib', 'scikit-learn', 'python-dotenv', 'bcrypt',
        'streamlit-authenticator', 'streamlit-option-menu'
    ]
    
    missing_packages = []
    installed_packages = []
    
    for package in required_packages:
        try:
            if package == 'PIL':
                import PIL
                print(f"✅ {package} - Installed")
                installed_packages.append(package)
            elif package == 'opencv-python':
                import cv2
                print(f"✅ {package} - Installed")
                installed_packages.append(package)
            else:
                __import__(package.replace('-', '_'))
                print(f"✅ {package} - Installed")
                installed_packages.append(package)
        except ImportError:
            print(f"❌ {package} - Not installed")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n⚠️  Missing packages: {', '.join(missing_packages)}")
        return missing_packages, installed_packages
    else:
        print("\n✅ All dependencies are already installed!")
        return [], installed_packages

def install_dependencies():
    """Install missing dependencies using the Windows-compatible requirements"""
    print("\n📦 Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements_windows.txt"])
        print("✅ Dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}")
        return False

def create_default_config():
    """Create default configuration file"""
    print("\n⚙️  Creating default configuration...")
    
    config = {
        "verification": {
            "similarity_threshold": 0.6,
            "max_file_size_mb": 10,
            "allowed_extensions": [".jpg", ".jpeg", ".png", ".bmp"],
            "face_detection_confidence": 0.8
        },
        "security": {
            "max_login_attempts": 3,
            "session_timeout_minutes": 30,
            "password_min_length": 8,
            "enable_audit_log": True
        },
        "ui": {
            "theme": "light",
            "page_title": "Enhanced Face Verification System",
            "sidebar_state": "expanded"
        },
        "analytics": {
            "enable_real_time": True,
            "chart_theme": "plotly_white",
            "export_formats": ["csv", "excel", "html"]
        }
    }
    
    try:
        with open("config.json", "w") as f:
            json.dump(config, f, indent=2)
        print("✅ Configuration file created: config.json")
        return True
    except Exception as e:
        print(f"❌ Error creating config file: {e}")
        return False

def create_default_users():
    """Create default user accounts"""
    print("\n👥 Creating default user accounts...")
    
    users = {
        "admin": {
            "username": "admin",
            "password": "admin123",  # This will be hashed
            "role": "admin",
            "email": "admin@example.com",
            "created_at": "2024-01-01T00:00:00Z"
        },
        "user": {
            "username": "user",
            "password": "user123",
            "role": "user",
            "email": "user@example.com",
            "created_at": "2024-01-01T00:00:00Z"
        }
    }
    
    try:
        with open("users.json", "w") as f:
            json.dump(users, f, indent=2)
        print("✅ Default users created: users.json")
        print("   Default credentials:")
        print("   - Admin: admin / admin123")
        print("   - User: user / user123")
        return True
    except Exception as e:
        print(f"❌ Error creating users file: {e}")
        return False

def create_directories():
    """Create necessary directories"""
    print("\n📁 Creating necessary directories...")
    
    directories = [
        "uploads",
        "exports",
        "logs",
        "temp",
        "reports"
    ]
    
    for directory in directories:
        try:
            Path(directory).mkdir(exist_ok=True)
            print(f"✅ Created directory: {directory}/")
        except Exception as e:
            print(f"⚠️  Directory {directory}/ already exists or could not be created")

def show_startup_instructions():
    """Show instructions for starting the system"""
    print("\n" + "=" * 60)
    print("🚀 Setup Complete! Here's how to start:")
    print("=" * 60)
    print()
    print("1. Start the enhanced Streamlit app:")
    print("   streamlit run streamlit_app_simple.py")
    print()
    print("2. Open your browser and go to:")
    print("   http://localhost:8501")
    print()
    print("3. Login with default credentials:")
    print("   Username: admin")
    print("   Password: admin123")
    print()
    print("4. Explore the new features:")
    print("   - Dashboard with real-time metrics")
    print("   - Advanced analytics and charts")
    print("   - User authentication and management")
    print("   - Configuration management")
    print("   - Batch processing capabilities")
    print()
    print("5. For batch processing, use:")
    print("   python batch_processor.py")
    print()
    print("📚 For more information, see README_ENHANCED.md")
    print("=" * 60)

def run_system_check():
    """Run the complete system check and setup"""
    if not check_python_version():
        return False
    
    missing_packages, installed_packages = check_dependencies()
    
    if missing_packages:
        print(f"\nInstall missing dependencies? (y/n): ", end="")
        try:
            response = input().lower().strip()
            if response == 'y':
                if not install_dependencies():
                    print("\n❌ System check failed. Please resolve the issues above.")
                    return False
            else:
                print("\n⚠️  Some dependencies are missing. The system may not work properly.")
        except KeyboardInterrupt:
            print("\n\n❌ Setup cancelled by user.")
            return False
    
    # Create necessary files and directories
    create_default_config()
    create_default_users()
    create_directories()
    
    return True

def main():
    """Main function"""
    print_banner()
    
    if run_system_check():
        show_startup_instructions()
    else:
        print("\n❌ Setup failed. Please check the errors above and try again.")
        sys.exit(1)

if __name__ == "__main__":
    main()
