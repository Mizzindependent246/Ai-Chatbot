#!/usr/bin/env python3
"""
Test script demonstrating TMT Transport Service freight tools
Shows practical examples of how to use all 5 tools
"""

import os
from pathlib import Path
from freight_tools import FreightTools

# Load environment
env_file = Path('.env')
if env_file.exists():
    with open(env_file, 'r') as f:
        for line in f:
            if line.strip() and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()

from chat_system import ChatSystem

def print_section(title):
    """Print a formatted section header"""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70 + "\n")

def print_result(result):
    """Pretty print tool results"""
    import json
    print(json.dumps(result, indent=2))

# Initialize chat system
chat = ChatSystem(api_key=os.getenv('OPENAI_API_KEY'))

# ==================== TOOL 1: Calculate Freight Rate ====================
print_section("TOOL 1: Calculate Freight Rate")
print("Calculating shipping cost for 500kg shipment over 150km (Express service)")

rate = chat.execute_freight_tool(
    'calculate_freight_rate',
    weight_kg=500,
    distance_km=150,
    service_type='express'
)
print_result(rate)

# ==================== TOOL 2: Estimate Delivery Time ====================
print_section("TOOL 2: Estimate Delivery Time")
print("Estimating delivery for 250km distance using Express service")

delivery = chat.execute_freight_tool(
    'estimate_delivery_time',
    distance_km=250,
    service_type='express'
)
print_result(delivery)

# ==================== TOOL 3: Validate Address ====================
print_section("TOOL 3: Validate Address")
print("Validating and parsing a delivery address")

address = chat.execute_freight_tool(
    'validate_address',
    address='123 Commercial Ave, Chicago, IL 60601'
)
print_result(address)

# ==================== TOOL 4: Convert Weight ====================
print_section("TOOL 4: Convert Weight")
print("Converting 1000 pounds to kilograms")

weight = chat.execute_freight_tool(
    'convert_weight',
    amount=1000,
    from_unit='lb',
    to_unit='kg'
)
print_result(weight)

# ==================== TOOL 5: Generate Freight Quote ====================
print_section("TOOL 5: Generate Freight Quote")
print("Creating complete freight quote from Chicago to New York")

quote = chat.execute_freight_tool(
    'generate_freight_quote',
    weight_kg=2000,
    distance_km=1200,
    service_type='standard',
    origin='Chicago, IL',
    destination='New York, NY'
)
print_result(quote)

# ==================== TOOL 6: List Available Tools ====================
print_section("Available Freight Tools")
tools = chat.get_available_tools()
for i, tool in enumerate(tools, 1):
    print(f"{i}. {tool['name']}")
    print(f"   Description: {tool['description']}")
    print(f"   Parameters: {', '.join(tool['parameters'])}\n")

print("\n" + "="*70)
print("  ✅ All tools tested successfully!")
print("="*70)
