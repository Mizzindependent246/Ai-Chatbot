#!/usr/bin/env python3
"""Test what the chatbot says about Barbados"""

import os
from pathlib import Path

# Load env
env_file = Path('.env')
if env_file.exists():
    with open(env_file, 'r') as f:
        for line in f:
            if line.strip() and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()

from chat_system import ChatSystem
from datetime import datetime

chat = ChatSystem(api_key=os.getenv('OPENAI_API_KEY'))

print("Current System Date:", datetime.now().strftime('%B %d, %Y'))
print("\n" + "="*70)
print("Testing Chatbot Response about Barbados")
print("="*70 + "\n")

# Test question about Barbados age
result = chat.send_message('How old is Barbados as a country? When did it gain independence?')
if result['success']:
    print('ChatBot Response:')
    print(result['response'])
    print(f'\nTokens used: {result["tokens"]["total"]}')
else:
    print(f'Error: {result["error"]}')

print("\n" + "="*70)
print("Barbados Independence: November 30, 1966")
print("Age as of April 7, 2026: ~59-60 years old")
print("="*70)
