"""Structured Diff Generation for JSON Comparison"""

import json
from typing import Any, Dict, List
from collections import OrderedDict


class DiffGenerator:
    """Generate structured diffs between JSON objects"""
    
    def generate_diff(self, expected: Dict, got: Dict, path: str = "") -> List[Dict]:
        """
        Generate structured diff between two JSON objects.
        
        Args:
            expected: Expected JSON object
            got: Generated JSON object
            path: Current path in the object (for recursion)
            
        Returns:
            List of diff entries with path, expected, got, and hint
        """
        diffs = []
        
        # Check if both are dicts
        if isinstance(expected, dict) and isinstance(got, dict):
            # Check key order
            expected_keys = list(expected.keys())
            got_keys = list(got.keys())
            
            if expected_keys != got_keys:
                diffs.append({
                    "path": path or "root",
                    "expected": expected_keys,
                    "got": got_keys,
                    "hint": "Key order or presence mismatch"
                })
            
            # Recursively check each key
            for key in expected_keys:
                new_path = f"{path}.{key}" if path else key
                
                if key not in got:
                    diffs.append({
                        "path": new_path,
                        "expected": expected[key],
                        "got": None,
                        "hint": "Missing key"
                    })
                else:
                    diffs.extend(self.generate_diff(expected[key], got[key], new_path))
        
        # Check if both are lists
        elif isinstance(expected, list) and isinstance(got, list):
            if len(expected) != len(got):
                diffs.append({
                    "path": path,
                    "expected": f"array length {len(expected)}",
                    "got": f"array length {len(got)}",
                    "hint": "Array length mismatch"
                })
            
            # Compare each element
            for i, (exp_item, got_item) in enumerate(zip(expected, got)):
                new_path = f"{path}[{i}]"
                diffs.extend(self.generate_diff(exp_item, got_item, new_path))
        
        # Compare values
        else:
            if not self._values_equal(expected, got):
                hint = self._get_hint(expected, got)
                diffs.append({
                    "path": path,
                    "expected": expected,
                    "got": got,
                    "hint": hint
                })
        
        return diffs
    
    def _values_equal(self, expected: Any, got: Any) -> bool:
        """Check if two values are equal (with type checking)"""
        # Handle None/null
        if expected is None and got is None:
            return True
        
        if expected is None or got is None:
            return False
        
        # Handle empty strings and "-"
        if expected == "" and got == "":
            return True
        
        if expected == "-" and got == "-":
            return True
        
        # Type must match
        if type(expected) != type(got):
            return False
        
        # For strings, exact match
        if isinstance(expected, str):
            return expected == got
        
        # For numbers, compare values
        if isinstance(expected, (int, float)):
            return abs(expected - got) < 1e-9
        
        # For other types, use equality
        return expected == got
    
    def _get_hint(self, expected: Any, got: Any) -> str:
        """Generate helpful hint for the difference"""
        # Type mismatch
        if type(expected) != type(got):
            return f"Type mismatch: expected {type(expected).__name__}, got {type(got).__name__}"
        
        # String differences
        if isinstance(expected, str) and isinstance(got, str):
            # Check for date format issues
            if "/" in expected and "T" in got:
                return "Date format: expected DD/MM/YYYY, got ISO format"
            if "T" in expected and "/" in got:
                return "Date format: expected ISO format, got DD/MM/YYYY"
            
            # Check for percentage format
            if "," in expected and "." in got:
                return "Decimal separator: expected comma, got dot"
            if "." in expected and "," in got:
                return "Decimal separator: expected dot, got comma"
            
            return "String value mismatch"
        
        # Number differences
        if isinstance(expected, (int, float)):
            return "Number value mismatch"
        
        return "Value mismatch"
    
    def format_diff_for_prompt(self, diffs: List[Dict]) -> str:
        """
        Format diffs for LLM repair prompt.
        
        Args:
            diffs: List of diff entries
            
        Returns:
            Formatted string for prompt
        """
        if not diffs:
            return "No errors found."
        
        lines = []
        for i, diff in enumerate(diffs, 1):
            lines.append(f"{i}. Path: {diff['path']}")
            lines.append(f"   Expected: {json.dumps(diff['expected'], ensure_ascii=False)}")
            lines.append(f"   Got: {json.dumps(diff['got'], ensure_ascii=False)}")
            lines.append(f"   Hint: {diff['hint']}")
            lines.append("")
        
        return "\n".join(lines)


def generate_diff(expected: Dict, got: Dict) -> List[Dict]:
    """
    Convenience function to generate diff.
    
    Args:
        expected: Expected JSON object
        got: Generated JSON object
        
    Returns:
        List of diff entries
    """
    generator = DiffGenerator()
    return generator.generate_diff(expected, got)
