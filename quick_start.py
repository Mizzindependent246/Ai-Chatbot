#!/usr/bin/env python3
"""
Quick Start Script - Get the AI Chat System running in 5 minutes
Run this script to set up and test the system
"""

import os
import sys
import subprocess
from pathlib import Path


def run_command(cmd, description):
    """Run a shell command and report status."""
    print(f"\n{'='*60}")
    print(f"⏳ {description}")
    print(f"{'='*60}")
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ {description} - Success!")
            return True
        else:
            print(f"❌ {description} - Failed!")
            print(result.stderr)
            return False
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False


def check_python_version():
    """Check if Python version is compatible."""
    print(f"\n{'='*60}")
    print("Checking Python version...")
    print(f"{'='*60}")
    
    version = sys.version_info
    if version.major >= 3 and version.minor >= 9:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} is compatible!")
        return True
    else:
        print(f"❌ Python 3.9+ required (found {version.major}.{version.minor})")
        return False


def check_api_key():
    """Check if valid API key is configured."""
    print(f"\n{'='*60}")
    print("Checking OpenAI API Key...")
    print(f"{'='*60}")
    
    # Check .env file
    env_file = Path(".env")
    if env_file.exists():
        with open(env_file, 'r') as f:
            content = f.read()
            if "sk-" in content or "your-api-key-here" not in content:
                print("✅ API key found in .env file!")
                return True
            else:
                print("⚠️  .env file exists but API key not configured")
                print("   Please edit .env and add your API key")
                return False
    else:
        print("⚠️  .env file not found")
        print("   Please create .env file with your API key")
        return False


def main():
    """Run the quick start script."""
    print("\n" + "="*60)
    print("  AI CHAT SYSTEM - QUICK START SETUP")
    print("="*60)
    
    # Check Python version
    if not check_python_version():
        print("\n❌ Setup failed: Python version incompatible")
        print("   Please install Python 3.9 or higher")
        return False
    
    # Check API key
    api_key_ok = check_api_key()
    if not api_key_ok:
        print("\n⚠️  Warning: API key not configured")
        print("   The system will fail when trying to send messages")
        print("   To fix: edit .env and add your OpenAI API key")
    
    # Install dependencies
    if run_command("pip install -r requirements.txt", "Installing dependencies"):
        print("\n📦 Dependencies installed successfully!")
    else:
        print("\n⚠️  Some dependencies failed to install")
        print("   You may need to install manually: pip install -r requirements.txt")
        return False
    
    # Run tests
    print(f"\n{'='*60}")
    print("Running test suite...")
    print(f"{'='*60}")
    result = subprocess.run("python test_suite.py", shell=True, capture_output=True, text=True)
    print(result.stdout)
    if result.returncode != 0:
        print(result.stderr)
    
    # Summary
    print(f"\n{'='*60}")
    print("SETUP COMPLETE!")
    print(f"{'='*60}")
    
    if api_key_ok:
        print("\n✅ Your system is ready to use!")
        print("\nNext steps:")
        print("1. Run the chat application:")
        print("   python example_chat.py")
        print("\n2. Or use it in your Python code:")
        print("   from chat_system import ChatSystem")
        print("   chat = ChatSystem(api_key='sk-...')")
        print("   response = chat.send_message('Hello!')")
    else:
        print("\n⚠️  System installed but API key not configured")
        print("\nTo enable the system:")
        print("1. Edit the .env file in this folder")
        print("2. Replace 'your-api-key-here' with your actual OpenAI API key")
        print("3. Save the file")
        print("4. Run: python example_chat.py")
    
    print("\n📚 For more information, see:")
    print("   - README_IMPLEMENTATION.md - Full documentation")
    print("   - DEVELOPER_GUIDE.md - Developer guide")
    print("   - sample_document.txt - Example for RAG testing")
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
