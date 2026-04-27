# TMT Transport Service - Freight Tools Documentation

## Overview
5 comprehensive freight and logistics tools have been added to your chatbot to automate common business operations.

---

## 🛠️ Available Tools

### 1. **Calculate Freight Rate**
Calculate shipping costs based on weight, distance, and service type.

**Parameters:**
- `weight_kg` (float): Shipment weight in kilograms
- `distance_km` (float): Shipping distance in kilometers  
- `service_type` (str): "economy", "standard", "express", or "overnight"

**Returns:**
- Base rate, weight charge, distance charge, service premium, and total cost

**Example:**
```python
result = chat.execute_freight_tool(
    'calculate_freight_rate',
    weight_kg=500,
    distance_km=150,
    service_type='express'
)
# Returns: {
#   "success": true,
#   "base_rate": 50.0,
#   "weight_charge": 5.0,
#   "distance_charge": 37.5,
#   "service_premium": 46.25,
#   "total": 138.75,
#   "currency": "USD"
# }
```

**Use Cases:**
- Quick freight cost estimates
- Compare pricing across service levels
- Generate internal quotes

---

### 2. **Estimate Delivery Time**
Calculate estimated delivery time based on distance and service type.

**Parameters:**
- `distance_km` (float): Shipping distance in kilometers
- `service_type` (str): "economy", "standard", "express", or "overnight"

**Returns:**
- Estimated hours, days, delivery date, and delivery time

**Example:**
```python
result = chat.execute_freight_tool(
    'estimate_delivery_time',
    distance_km=250,
    service_type='express'
)
# Returns: {
#   "success": true,
#   "service_type": "express",
#   "estimated_hours": 27,
#   "estimated_days": 1.1,
#   "estimated_delivery_date": "2026-04-23",
#   "estimated_delivery_time": "21:37"
# }
```

**Use Cases:**
- Provide customers with ETA
- Plan logistics operations
- Set customer expectations

---

### 3. **Validate Address**
Validate and parse address components for shipments.

**Parameters:**
- `address` (str): Full address string to validate

**Returns:**
- Parsed street, city, state, ZIP components
- Validation status and warnings

**Example:**
```python
result = chat.execute_freight_tool(
    'validate_address',
    address='123 Commercial Ave, Chicago, IL 60601'
)
# Returns: {
#   "success": true,
#   "valid": true,
#   "street": "123 Commercial Ave",
#   "city": "Chicago",
#   "state": "IL",
#   "zip": "60601"
# }
```

**Use Cases:**
- Validate customer shipping addresses
- Standardize address format
- Catch formatting errors early

---

### 4. **Convert Weight**
Convert weight between different units.

**Parameters:**
- `amount` (float): Weight amount
- `from_unit` (str): Source unit - "kg", "lb", "ton", "g"
- `to_unit` (str): Target unit - "kg", "lb", "ton", "g"

**Returns:**
- Converted weight value and units

**Example:**
```python
result = chat.execute_freight_tool(
    'convert_weight',
    amount=1000,
    from_unit='lb',
    to_unit='kg'
)
# Returns: {
#   "success": true,
#   "original": 1000.0,
#   "from_unit": "lb",
#   "converted": 453.59,
#   "to_unit": "kg"
# }
```

**Use Cases:**
- Convert customer-provided weights
- International shipment handling
- System unit standardization

---

### 5. **Generate Freight Quote**
Generate comprehensive freight quote with all details.

**Parameters:**
- `weight_kg` (float): Shipment weight in kilograms
- `distance_km` (float): Shipping distance in kilometers
- `service_type` (str): Service level
- `origin` (str): Origin address/city
- `destination` (str): Destination address/city

**Returns:**
- Complete quote with pricing, delivery estimate, quote ID, valid dates

**Example:**
```python
result = chat.execute_freight_tool(
    'generate_freight_quote',
    weight_kg=2000,
    distance_km=1200,
    service_type='standard',
    origin='Chicago, IL',
    destination='New York, NY'
)
# Returns: {
#   "success": true,
#   "quote_id": "QT-20260421-001",
#   "origin": "Chicago, IL",
#   "destination": "New York, NY",
#   "total_cost": 560.5,
#   "valid_until": "2026-04-28",
#   "service_type": "standard",
#   ...rate and delivery details...
# }
```

**Use Cases:**
- Generate official quotes for customers
- Email-ready quote summaries
- Contract documentation

---

## 🔗 API Integration

### Get Available Tools
**Endpoint:** `GET /api/tools`

**Response:**
```json
{
  "success": true,
  "tools": [
    {
      "name": "calculate_freight_rate",
      "description": "Calculate shipping costs...",
      "parameters": ["weight_kg", "distance_km", "service_type"]
    },
    ...
  ],
  "count": 5
}
```

### Execute a Tool
**Endpoint:** `POST /api/tools/execute`

**Request:**
```json
{
  "tool": "calculate_freight_rate",
  "weight_kg": 500,
  "distance_km": 150,
  "service_type": "express"
}
```

**Response:**
```json
{
  "success": true,
  "base_rate": 50.0,
  "weight_charge": 5.0,
  "distance_charge": 37.5,
  "service_premium": 46.25,
  "total": 138.75,
  "currency": "USD"
}
```

---

## 💡 Using Tools in Chat

You can reference these tools in chat queries:

**Examples:**
- "What's the shipping cost for 500kg going 150km express?"
- "How long would overnight delivery take to New York?"
- "Convert 1000 pounds to kilograms"
- "Generate a quote for 2 tons from Chicago to LA"
- "Validate this address: 123 Main St, Boston, MA 02101"

---

## 📊 Pricing Model

### Service Type Multipliers:
- **Economy**: 0.8x (slowest, cheapest)
- **Standard**: 1.0x (baseline)
- **Express**: 1.5x (fast delivery)
- **Overnight**: 2.0x (fastest)

### Rate Calculation:
- Base Rate: $50.00
- Weight Rate: $0.01 per kg
- Distance Rate: $0.25 per km
- Service Premium: Applied as multiplier

---

## 🚀 Testing

Run the test script to verify all tools:
```bash
python test_freight_tools.py
```

This will demonstrate all 5 tools with real examples.

---

## 📋 File Structure

```
chatbot/
├── freight_tools.py          # Main freight tools module (5 tools)
├── chat_system.py            # Updated with tool execution methods
├── web_chat.py               # Updated with /api/tools endpoints
├── test_freight_tools.py     # Test suite for all tools
└── FREIGHT_TOOLS.md          # This documentation
```

---

## ✅ Features

✅ Accurate cost calculations  
✅ Real-time delivery estimates  
✅ Address validation & parsing  
✅ Multi-unit weight conversion  
✅ Professional quote generation  
✅ Comprehensive docstrings  
✅ Error handling  
✅ REST API integration  
✅ Test suite included  

---

## 🔧 Customization

To modify rates or service types, edit `freight_tools.py`:

```python
# Modify base rates
base_rate = 50.0          # Change base charge
weight_rate = 0.01        # Change per-kg rate
distance_rate = 0.25      # Change per-km rate

# Modify service multipliers
service_multipliers = {
    'economy': 0.8,
    'standard': 1.0,
    'express': 1.5,
    'overnight': 2.0
}
```

---

## 📞 Support

All tools include comprehensive docstrings. View them:
```python
from freight_tools import FreightTools
help(FreightTools.calculate_freight_rate)
```

---

**Generated:** April 21, 2026  
**For:** TMT Transport Service Chatbot
