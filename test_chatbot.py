#!/usr/bin/env python3
"""
Test script to verify chatbot functionality and check for date/time issues
"""

import os
import sys
from datetime import datetime
from pathlib import Path

# Set up environment
env_file = Path(__file__).parent / '.env'
if env_file.exists():
    with open(env_file, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()

print("\n" + "="*70)
print("CHATBOT FUNCTIONALITY & DATE/TIME DIAGNOSTIC TEST")
print("="*70)

# Check system date/time
print(f"\n📅 System Date/Time: {datetime.now()}")
print(f"   Formatted: {datetime.now().strftime('%A, %B %d, %Y at %H:%M:%S')}")

# Check API key
print(f"\n🔑 API Key Status:")
api_key = os.getenv('OPENAI_API_KEY', '')
if api_key:
    print(f"   ✓ API Key loaded (length: {len(api_key)})")
    print(f"   ✓ Starts with: {api_key[:20]}...")
else:
    print(f"   ✗ API Key NOT loaded")
    sys.exit(1)

# Test OpenAI connection
print(f"\n🔗 Testing OpenAI API Connection...")
try:
    from openai import OpenAI
    
    client = OpenAI(api_key=api_key)
    
    # Try to get models list (lightweight test)
    print("   Attempting to connect to OpenAI...")
    
    # Simple test message
    from chat_system import ChatSystem
    
    chat = ChatSystem(api_key=api_key)
    print(f"   ✓ ChatSystem initialized")
    
    # Try sending a simple message
    print(f"\n💬 Testing Simple Chat Message...")
    result = chat.send_message("Hello! Can you briefly tell me what today's date is?")
    
    if result['success']:
        print(f"   ✓ Chat successful!")
        print(f"   Response: {result['response'][:100]}...")
        print(f"   Tokens used: {result['tokens']['total']}")
        print(f"\n✅ CHATBOT IS FULLY FUNCTIONAL")
        print(f"   Date/Time issue is NOT affecting functionality")
    else:
        print(f"   ✗ Chat failed: {result['error']}")
        if "401" in str(result['error']) or "invalid" in str(result['error']).lower():
            print(f"   ⚠️  API Key appears to be invalid")
        elif "date" in str(result['error']).lower() or "time" in str(result['error']).lower():
            print(f"   ⚠️  Possible date/time related error")
        else:
            print(f"   Other error (may not be date-related)")
    
except Exception as e:
    error_str = str(e)
    print(f"   ✗ Error: {error_str[:100]}")
    
    if "401" in error_str or "unauthorized" in error_str.lower():
        print(f"   ⚠️  API KEY ISSUE - Check your API key validity")
    elif "date" in error_str.lower() or "time" in error_str.lower() or "timestamp" in error_str.lower():
        print(f"   ⚠️  POSSIBLE DATE/TIME ISSUE DETECTED")
        print(f"   This could be affecting API authentication")
    else:
        print(f"   Other issue (likely not date-related)")

print("\n" + "="*70)
