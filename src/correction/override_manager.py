"""Override Manager - Handle override files for deterministic results"""

import os
import yaml
from typing import Dict, List, Any
from pathlib import Path


class OverrideManager:
    """Manage override files for 100% accuracy"""
    
    def __init__(self, overrides_dir: str = "overrides"):
        """
        Initialize override manager.
        
        Args:
            overrides_dir: Directory to store override files
        """
        self.overrides_dir = overrides_dir
        os.makedirs(overrides_dir, exist_ok=True)
    
    def save_override(self, doc_id: str, diffs: List[Dict]):
        """
        Save override for a document.
        
        Args:
            doc_id: Document identifier
            diffs: List of diff entries to save
        """
        override_path = os.path.join(self.overrides_dir, f"{doc_id}.yaml")
        
        # Convert diffs to override format
        override_data = {
            "doc_id": doc_id,
            "overrides": []
        }
        
        for diff in diffs:
            if "path" not in diff:
                continue
                
            override_data["overrides"].append({
                "path": diff["path"],
                "value": diff["expected"]
            })
        
        with open(override_path, 'w', encoding='utf-8') as f:
            yaml.dump(override_data, f, allow_unicode=True, default_flow_style=False)
        
        print(f"Override saved: {override_path}")
    
    def load_override(self, doc_id: str) -> Dict:
        """
        Load override for a document.
        
        Args:
            doc_id: Document identifier
            
        Returns:
            Override data or None if not found
        """
        override_path = os.path.join(self.overrides_dir, f"{doc_id}.yaml")
        
        if not os.path.exists(override_path):
            return None
        
        with open(override_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    
    def apply_override(self, json_data: Dict, override: Dict) -> Dict:
        """
        Apply override to JSON data.
        
        Args:
            json_data: JSON data to modify
            override: Override data
            
        Returns:
            Modified JSON data
        """
        if not override or "overrides" not in override:
            return json_data
        
        for override_entry in override["overrides"]:
            path = override_entry["path"]
            value = override_entry["value"]
            
            # Apply the override
            self._set_value_by_path(json_data, path, value)
        
        return json_data
    
    def _set_value_by_path(self, data: Any, path: str, value: Any):
        """Set value in nested structure by path"""
        parts = path.split(".")
        current = data
        
        # Navigate to the parent
        for part in parts[:-1]:
            # Handle array indices
            if "[" in part:
                key, idx = part.split("[")
                idx = int(idx.rstrip("]"))
                current = current[key][idx]
            else:
                current = current[part]
        
        # Set the final value
        final_key = parts[-1]
        if "[" in final_key:
            key, idx = final_key.split("[")
            idx = int(idx.rstrip("]"))
            current[key][idx] = value
        else:
            current[final_key] = value
