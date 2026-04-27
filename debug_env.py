#!/usr/bin/env python3
"""Test script to debug API key loading"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env
env_path = Path(__file__).parent / '.env'
print(f"Loading .env from: {env_path}")
print(f"File exists: {env_path.exists()}")

load_dotenv(dotenv_path=env_path, override=True)

# Get API key
api_key = os.getenv('OPENAI_API_KEY', '').strip()
print(f"\nAPI Key found: {'Yes' if api_key else 'No'}")
print(f"API Key length: {len(api_key)}")
print(f"First 30 chars: {api_key[:30]}")
print(f"Contains 'sk-': {'Yes' if api_key.startswith('sk-') else 'No'}")
print(f"Contains 'your-api-key': {'Yes' if 'your-api-key' in api_key.lower() else 'No'}")

if api_key:
    print("\n✓ API key loaded successfully!")
else:
    print("\n✗ API key not found!")

print("\nAll environment variables:")
for key, value in os.environ.items():
    if 'KEY' in key.upper():
        print(f"  {key}={value[:20]}..." if len(str(value)) > 20 else f"  {key}={value}")
