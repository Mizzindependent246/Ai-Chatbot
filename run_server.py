#!/usr/bin/env python3
"""
Simple wrapper to start the web chat with proper environment handling
"""

import os
import sys
from pathlib import Path

# Get the directory of this script
script_dir = Path(__file__).parent

# Read .env file and set environment variables BEFORE any imports
env_file = script_dir / '.env'
if env_file.exists():
    print(f"Reading .env from: {env_file}")
    with open(env_file, 'r', encoding='utf-8') as f:
        current_section = None
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            # Skip empty lines and comments
            if not line or line.startswith('#'):
                continue
            # Parse KEY=VALUE
            if '=' in line:
                key, value = line.split('=', 1)
                key = key.strip()
                value = value.strip()
                os.environ[key] = value
                if 'KEY' in key.upper() or 'TOKEN' in key.upper():
                    print(f"✓ Set {key} (length: {len(value)})")

print("\nStarting Web Chat System...\n")

# NOW import and run the web app
from web_chat import app

if __name__ == '__main__':
    print("\n" + "="*60)
    print("  AI CHAT SYSTEM - WEB INTERFACE")
    print("="*60)
    print("\n🚀 Starting server on http://localhost:5000")
    print("⚠️  Press CTRL+C to stop the server")
    print("="*60 + "\n")
    
    app.run(debug=True, host='localhost', port=5000)
