"""
Freight & Logistics Tools for TMT Transport Service Chatbot
Provides practical utilities for freight operations and customer inquiries
"""

from datetime import datetime, timedelta
from typing import Dict, List, Tuple
import re


class FreightTools:
    """Suite of tools for freight and logistics operations"""
    
    @staticmethod
    def calculate_freight_rate(
        weight_kg: float, 
        distance_km: float, 
        service_type: str = "standard"
    ) -> Dict:
        """
        Calculate shipping costs based on weight, distance, and service type.
        
        Args:
            weight_kg (float): Weight of shipment in kilograms
            distance_km (float): Shipping distance in kilometers
            service_type (str): Type of service - "standard", "express", or "economy"
        
        Returns:
            Dict: Contains rate breakdown with base rate, distance charge, service premium, and total
        
        Example:
            >>> FreightTools.calculate_freight_rate(500, 150, "express")
            {
                'success': True,
                'base_rate': 50.0,
                'weight_charge': 5.0,
                'distance_charge': 37.5,
                'service_premium': 25.0,
                'total': 117.5,
                'currency': 'USD'
            }
        """
        try:
            # Validate inputs
            if weight_kg <= 0 or distance_km <= 0:
                return {'success': False, 'error': 'Weight and distance must be positive'}
            
            # Base rates
            base_rate = 50.0  # Base charge
            weight_rate = 0.01  # Per kg
            distance_rate = 0.25  # Per km
            
            # Service multipliers
            service_multipliers = {
                'economy': 0.8,
                'standard': 1.0,
                'express': 1.5,
                'overnight': 2.0
            }
            
            multiplier = service_multipliers.get(service_type.lower(), 1.0)
            
            # Calculate components
            weight_charge = weight_kg * weight_rate
            distance_charge = distance_km * distance_rate
            subtotal = base_rate + weight_charge + distance_charge
            service_premium = subtotal * (multiplier - 1)
            total = subtotal + service_premium
            
            return {
                'success': True,
                'base_rate': round(base_rate, 2),
                'weight_charge': round(weight_charge, 2),
                'distance_charge': round(distance_charge, 2),
                'service_premium': round(service_premium, 2),
                'total': round(total, 2),
                'service_type': service_type.lower(),
                'currency': 'USD'
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    @staticmethod
    def estimate_delivery_time(
        distance_km: float,
        service_type: str = "standard",
        current_time: datetime = None
    ) -> Dict:
        """
        Estimate delivery time based on distance and service type.
        
        Args:
            distance_km (float): Shipping distance in kilometers
            service_type (str): Type of service - "economy", "standard", "express", "overnight"
            current_time (datetime): Current time for calculation (defaults to now)
        
        Returns:
            Dict: Contains estimated delivery time and date
        
        Example:
            >>> FreightTools.estimate_delivery_time(500, "express")
            {
                'success': True,
                'service_type': 'express',
                'estimated_hours': 24,
                'estimated_days': 1,
                'estimated_delivery_date': '2026-04-22'
            }
        """
        try:
            if distance_km <= 0:
                return {'success': False, 'error': 'Distance must be positive'}
            
            # Average speeds (km/hour)
            speeds = {
                'economy': 40,      # 2-3 days
                'standard': 60,     # 1-2 days
                'express': 80,      # Same day or next day
                'overnight': 120    # Overnight
            }
            
            speed = speeds.get(service_type.lower(), 60)
            hours = distance_km / speed
            
            # Add buffer for processing
            if service_type.lower() == 'overnight':
                hours = max(hours, 12)  # Minimum 12 hours
            else:
                hours += 4  # Add 4 hours buffer
            
            days = hours / 24
            
            if current_time is None:
                current_time = datetime.now()
            
            delivery_time = current_time + timedelta(hours=hours)
            
            return {
                'success': True,
                'service_type': service_type.lower(),
                'estimated_hours': int(hours),
                'estimated_days': round(days, 1),
                'estimated_delivery_date': delivery_time.strftime('%Y-%m-%d'),
                'estimated_delivery_time': delivery_time.strftime('%H:%M')
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    @staticmethod
    def validate_address(address: str) -> Dict:
        """
        Validate and parse address components for shipment.
        
        Args:
            address (str): Full address string to validate
        
        Returns:
            Dict: Contains validation status and parsed address components
        
        Example:
            >>> FreightTools.validate_address("123 Main St, New York, NY 10001")
            {
                'success': True,
                'valid': True,
                'street': '123 Main St',
                'city': 'New York',
                'state': 'NY',
                'zip': '10001'
            }
        """
        try:
            if not address or len(address.strip()) < 5:
                return {'success': False, 'error': 'Address too short'}
            
            # Try to parse address components
            parts = [p.strip() for p in address.split(',')]
            
            result = {
                'success': True,
                'valid': len(parts) >= 2,
                'raw_address': address
            }
            
            if len(parts) >= 1:
                result['street'] = parts[0]
            if len(parts) >= 2:
                result['city'] = parts[1]
            if len(parts) >= 3:
                # Try to extract state and zip
                state_zip = parts[2].strip().split()
                result['state'] = state_zip[0] if state_zip else None
                result['zip'] = state_zip[1] if len(state_zip) > 1 else None
            
            # Validate ZIP code format (basic)
            if 'zip' in result and result['zip']:
                if not re.match(r'^\d{5}(-\d{4})?$', result['zip']):
                    result['valid'] = False
                    result['warning'] = 'ZIP code format may be invalid'
            
            return result
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    @staticmethod
    def convert_weight(
        amount: float,
        from_unit: str,
        to_unit: str
    ) -> Dict:
        """
        Convert weight between different units.
        
        Args:
            amount (float): Amount to convert
            from_unit (str): Source unit - "kg", "lb", "ton", "g"
            to_unit (str): Target unit - "kg", "lb", "ton", "g"
        
        Returns:
            Dict: Contains converted weight and metadata
        
        Example:
            >>> FreightTools.convert_weight(500, "lb", "kg")
            {
                'success': True,
                'original': 500.0,
                'from_unit': 'lb',
                'converted': 226.8,
                'to_unit': 'kg'
            }
        """
        try:
            if amount < 0:
                return {'success': False, 'error': 'Amount must be non-negative'}
            
            # Conversion factors to kg
            to_kg = {
                'kg': 1.0,
                'g': 0.001,
                'lb': 0.453592,
                'lbs': 0.453592,
                'ton': 1000.0,
                'metric_ton': 1000.0
            }
            
            from_key = from_unit.lower()
            to_key = to_unit.lower()
            
            if from_key not in to_kg or to_key not in to_kg:
                return {'success': False, 'error': f'Unsupported unit. Use: {list(to_kg.keys())}'}
            
            # Convert through kg
            kg_value = amount * to_kg[from_key]
            converted = kg_value / to_kg[to_key]
            
            return {
                'success': True,
                'original': amount,
                'from_unit': from_unit,
                'converted': round(converted, 2),
                'to_unit': to_unit
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    @staticmethod
    def generate_freight_quote(
        weight_kg: float,
        distance_km: float,
        service_type: str = "standard",
        origin: str = "Origin",
        destination: str = "Destination"
    ) -> Dict:
        """
        Generate a comprehensive freight quote combining rate, delivery time, and details.
        
        Args:
            weight_kg (float): Weight in kilograms
            distance_km (float): Distance in kilometers
            service_type (str): Service type - "economy", "standard", "express", "overnight"
            origin (str): Origin address/city
            destination (str): Destination address/city
        
        Returns:
            Dict: Complete quote with pricing, timing, and terms
        
        Example:
            >>> FreightTools.generate_freight_quote(1000, 250, "express", "Chicago", "New York")
            {
                'success': True,
                'quote_id': 'QT-20260421-001',
                'origin': 'Chicago',
                'destination': 'New York',
                'weight_kg': 1000,
                'distance_km': 250,
                'service_type': 'express',
                'rate': {...},
                'delivery_estimate': {...},
                'total_cost': 500.5,
                'valid_until': '2026-04-28',
                'created_at': '2026-04-21'
            }
        """
        try:
            # Get rate
            rate_info = FreightTools.calculate_freight_rate(weight_kg, distance_km, service_type)
            if not rate_info['success']:
                return {'success': False, 'error': 'Failed to calculate rate'}
            
            # Get delivery estimate
            delivery_info = FreightTools.estimate_delivery_time(distance_km, service_type)
            if not delivery_info['success']:
                return {'success': False, 'error': 'Failed to estimate delivery'}
            
            # Generate quote ID
            quote_id = f"QT-{datetime.now().strftime('%Y%m%d')}-{int(weight_kg % 1000):03d}"
            
            # Calculate valid until date (7 days)
            valid_until = (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d')
            
            return {
                'success': True,
                'quote_id': quote_id,
                'origin': origin,
                'destination': destination,
                'weight_kg': weight_kg,
                'distance_km': distance_km,
                'service_type': service_type,
                'rate': rate_info,
                'delivery_estimate': delivery_info,
                'total_cost': rate_info['total'],
                'currency': 'USD',
                'valid_until': valid_until,
                'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'terms': 'Payment due upon pickup. Standard insurance included.'
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}


# Convenient tool functions for direct use in chatbot
def get_freight_tools_list() -> List[Dict]:
    """
    Get a list of all available freight tools for documentation.
    
    Returns:
        List[Dict]: List of tool descriptions
    """
    return [
        {
            'name': 'calculate_freight_rate',
            'description': 'Calculate shipping costs based on weight, distance, and service type',
            'parameters': ['weight_kg', 'distance_km', 'service_type']
        },
        {
            'name': 'estimate_delivery_time',
            'description': 'Estimate delivery time and date based on distance and service type',
            'parameters': ['distance_km', 'service_type']
        },
        {
            'name': 'validate_address',
            'description': 'Validate and parse address components for shipment',
            'parameters': ['address']
        },
        {
            'name': 'convert_weight',
            'description': 'Convert weight between different units (kg, lb, ton, g)',
            'parameters': ['amount', 'from_unit', 'to_unit']
        },
        {
            'name': 'generate_freight_quote',
            'description': 'Generate a comprehensive freight quote with pricing and delivery estimate',
            'parameters': ['weight_kg', 'distance_km', 'service_type', 'origin', 'destination']
        }
    ]
