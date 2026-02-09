"""Template Matcher - Validate JSON against template"""

import json
from typing import Dict, List
from collections import OrderedDict


class TemplateMatcher:
    """Validate JSON structure against template"""
    
    def validate_structure(self, json_data: Dict, template: Dict) -> List[Dict]:
        """
        Validate that JSON matches template structure.
        
        Args:
            json_data: JSON data to validate
            template: Template to validate against
            
        Returns:
            List of violations (empty if valid)
        """
        violations = []
        
        # Convert to OrderedDict if not already
        if not isinstance(json_data, OrderedDict):
            json_data = OrderedDict(json_data)
        
        if not isinstance(template, OrderedDict):
            template = OrderedDict(template)
        
        # Check key order and presence
        violations.extend(self._check_keys(json_data, template))
        
        # Check types
        violations.extend(self._check_types(json_data, template))
        
        return violations
    
    def _check_keys(self, data: Dict, template: Dict, path: str = "") -> List[Dict]:
        """Check that keys match in order"""
        violations = []
        
        data_keys = list(data.keys())
        template_keys = list(template.keys())
        
        # Check order
        if data_keys != template_keys:
            violations.append({
                "path": path or "root",
                "expected": template_keys,
                "got": data_keys,
                "type": "key_order"
            })
        
        # Recursively check nested dicts
        for key in template_keys:
            if key in data:
                new_path = f"{path}.{key}" if path else key
                
                if isinstance(template[key], dict) and isinstance(data[key], dict):
                    violations.extend(self._check_keys(data[key], template[key], new_path))
        
        return violations
    
    def _check_types(self, data: Dict, template: Dict, path: str = "") -> List[Dict]:
        """Check that types match"""
        violations = []
        
        for key in template.keys():
            if key not in data:
                continue
            
            new_path = f"{path}.{key}" if path else key
            
            template_val = template[key]
            data_val = data[key]
            
            # Skip None values
            if template_val is None or data_val is None:
                continue
            
            # Check type match
            if type(template_val) != type(data_val):
                violations.append({
                    "path": new_path,
                    "expected": type(template_val).__name__,
                    "got": type(data_val).__name__,
                    "type": "type_mismatch"
                })
            
            # Recursively check nested structures
            elif isinstance(template_val, dict) and isinstance(data_val, dict):
                violations.extend(self._check_types(data_val, template_val, new_path))
            
            elif isinstance(template_val, list) and isinstance(data_val, list):
                # Check list items if both have items
                if template_val and data_val:
                    for i, (t_item, d_item) in enumerate(zip(template_val, data_val)):
                        if isinstance(t_item, dict) and isinstance(d_item, dict):
                            violations.extend(self._check_types(d_item, t_item, f"{new_path}[{i}]"))
        
        return violations


def validate_against_template(json_data: Dict, template: Dict) -> List[Dict]:
    """
    Convenience function to validate against template.
    
    Args:
        json_data: JSON data to validate
        template: Template to validate against
        
    Returns:
        List of violations
    """
    matcher = TemplateMatcher()
    return matcher.validate_structure(json_data, template)
