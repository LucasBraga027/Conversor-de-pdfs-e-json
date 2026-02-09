"""JSON Schema Validation"""

import json
import re
from typing import Dict, List, Any


class SchemaValidator:
    """Validate JSON schema and data types"""
    
    def validate(self, json_data: Dict, template: Dict = None) -> List[str]:
        """
        Validate JSON data.
        
        Args:
            json_data: JSON data to validate
            template: Optional template to validate against
            
        Returns:
            List of validation error messages (empty if valid)
        """
        errors = []
        
        # Basic JSON structure validation
        if not isinstance(json_data, dict):
            errors.append("Root must be a JSON object (dict)")
            return errors
        
        # If template provided, validate structure
        if template:
            errors.extend(self._validate_structure(json_data, template))
        
        # Validate date formats
        errors.extend(self._validate_dates(json_data))
        
        return errors
    
    def _validate_structure(self, data: Dict, template: Dict, path: str = "") -> List[str]:
        """Validate structure matches template"""
        errors = []
        
        # Check keys match
        data_keys = set(data.keys())
        template_keys = set(template.keys())
        
        missing_keys = template_keys - data_keys
        extra_keys = data_keys - template_keys
        
        for key in missing_keys:
            errors.append(f"Missing key at {path}.{key}" if path else f"Missing key: {key}")
        
        for key in extra_keys:
            errors.append(f"Extra key at {path}.{key}" if path else f"Extra key: {key}")
        
        # Recursively validate nested structures
        for key in template_keys & data_keys:
            new_path = f"{path}.{key}" if path else key
            
            if isinstance(template[key], dict) and isinstance(data[key], dict):
                errors.extend(self._validate_structure(data[key], template[key], new_path))
            elif isinstance(template[key], list) and isinstance(data[key], list):
                # Validate list items if template has items
                if template[key] and data[key]:
                    for i, item in enumerate(data[key]):
                        if isinstance(template[key][0], dict) and isinstance(item, dict):
                            errors.extend(self._validate_structure(item, template[key][0], f"{new_path}[{i}]"))
        
        return errors
    
    def _validate_dates(self, data: Any, path: str = "") -> List[str]:
        """Validate date formats"""
        errors = []
        
        if isinstance(data, dict):
            for key, value in data.items():
                new_path = f"{path}.{key}" if path else key
                
                # Check for date fields in main object (should be ISO)
                if "data" in key.lower() or "date" in key.lower():
                    if isinstance(value, str) and value and value not in ["", "-"]:
                        # Check if in agenda (should be DD/MM/YYYY)
                        if "agenda" in path.lower():
                            if not re.match(r"\d{2}/\d{2}/\d{4}", value):
                                errors.append(f"Invalid date format at {new_path}: expected DD/MM/YYYY, got {value}")
                        else:
                            # Main object dates should be ISO
                            if not re.match(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z", value):
                                errors.append(f"Invalid date format at {new_path}: expected ISO format, got {value}")
                
                # Recurse into nested structures
                errors.extend(self._validate_dates(value, new_path))
        
        elif isinstance(data, list):
            for i, item in enumerate(data):
                errors.extend(self._validate_dates(item, f"{path}[{i}]"))
        
        return errors


def validate_json(json_data: Dict, template: Dict = None) -> List[str]:
    """
    Convenience function to validate JSON.
    
    Args:
        json_data: JSON data to validate
        template: Optional template to validate against
        
    Returns:
        List of validation errors
    """
    validator = SchemaValidator()
    return validator.validate(json_data, template)
