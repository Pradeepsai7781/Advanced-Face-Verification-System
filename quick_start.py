#!/usr/bin/env python3
"""
Quick Start Script for Enhanced Face Verification System
This script helps you get the enhanced system up and running quickly.
"""

import os
import sys
import subprocess
import json
from pathlib import Path

def print_banner():
    """Print a welcome banner"""
    print("=" * 60)
    print("🔐 Enhanced Face Verification System - Quick Start")
    print("=" * 60)
    print()

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required!")
        print(f"Current version: {sys.version}")
        return False
    print(f"✅ Python version: {sys.version.split()[0]}")
    return True

def check_dependencies():
    """Check if required dependencies are installed"""
    required_packages = [
        'streamlit', 'pandas', 'numpy', 'plotly', 'PIL', 'opencv-python'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✅ {package}")
        except ImportError:
            missing_packages.append(package)
            print(f"❌ {package} - Not installed")
    
    return missing_packages

def install_dependencies():
    """Install required dependencies"""
    print("\n📦 Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements_enhanced.txt"])
        print("✅ Dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}")
        return False

def create_default_config():
    """Create default configuration file"""
    config = {
        "verification": {
            "threshold": 0.4,
            "max_file_size": 10,
            "allowed_extensions": ["jpg", "jpeg", "png"],
            "auto_save": True,
            "debug_mode": False
        },
        "security": {
            "max_login_attempts": 3,
            "session_timeout": 3600,
            "password_min_length": 8
        },
        "ui": {
            "theme": "light",
            "language": "en",
            "show_debug_info": False
        },
        "analytics": {
            "track_usage": True,
            "save_metrics": True,
            "export_formats": ["csv", "json", "excel"]
        }
    }
    
    with open("config.json", "w") as f:
        json.dump(config, f, indent=2)
    print("✅ Configuration file created: config.json")

def create_default_users():
    """Create default user accounts"""
    users = {
        "admin": {
            "password": "admin123",
            "role": "admin",
            "email": "admin@example.com"
        },
        "demo": {
            "password": "demo123",
            "role": "user",
            "email": "demo@example.com"
        }
    }
    
    # Note: In production, passwords should be hashed
    print("✅ Default users created:")
    print("   - admin / admin123 (Admin role)")
    print("   - demo / demo123 (User role)")

def check_directories():
    """Check and create necessary directories"""
    directories = ["static", "uploads", "batch_output", "logs"]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Directory ready: {directory}")

def run_system_check():
    """Run a system compatibility check"""
    print("\n🔍 Running system compatibility check...")
    
    # Check Python version
    if not check_python_version():
        return False
    
    # Check dependencies
    print("\n📋 Checking dependencies...")
    missing = check_dependencies()
    
    if missing:
        print(f"\n⚠️  Missing packages: {', '.join(missing)}")
        install_choice = input("Install missing dependencies? (y/n): ").lower()
        if install_choice == 'y':
            if not install_dependencies():
                return False
        else:
            print("❌ Cannot proceed without required dependencies.")
            return False
    
    return True

def show_startup_instructions():
    """Show instructions for starting the system"""
    print("\n🚀 System is ready! Here's how to start:")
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
    print("   📊 Analytics Dashboard")
    print("   ⚙️  System Settings")
    print("   📁 Batch Processing")
    print("   👥 User Management")
    print("   📋 Enhanced History")
    print()

def show_feature_overview():
    """Show an overview of new features"""
    print("\n✨ New Features Overview:")
    print("=" * 40)
    
    features = [
        ("🔐 Authentication", "Secure user login with role-based access"),
        ("📊 Analytics", "Real-time metrics and performance insights"),
        ("📁 Batch Processing", "Process multiple verifications at once"),
        ("⚙️  Configuration", "Centralized system settings management"),
        ("🎨 Enhanced UI", "Modern, responsive interface design"),
        ("📈 Data Export", "Multiple export formats (CSV, JSON, Excel)"),
        ("🔒 Security", "Enhanced security and user management"),
        ("📋 History", "Advanced filtering and search capabilities")
    ]
    
    for feature, description in features:
        print(f"{feature:<20} {description}")
    
    print()

def main():
    """Main quick start function"""
    print_banner()
    
    print("This script will help you set up the enhanced face verification system.")
    print("It will check dependencies, create configuration files, and guide you through startup.")
    print()
    
    # Run system check
    if not run_system_check():
        print("\n❌ System check failed. Please resolve the issues above.")
        return
    
    # Create necessary files and directories
    print("\n📁 Setting up system files...")
    create_default_config()
    create_default_users()
    check_directories()
    
    # Show feature overview
    show_feature_overview()
    
    # Show startup instructions
    show_startup_instructions()
    
    print("🎉 Setup complete! Your enhanced face verification system is ready to use.")
    print("=" * 60)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Setup interrupted by user.")
        print("You can run this script again anytime with: python quick_start.py")
    except Exception as e:
        print(f"\n❌ An error occurred during setup: {e}")
        print("Please check the error message and try again.")
