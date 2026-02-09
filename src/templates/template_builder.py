"""Template Builder - Build templates from JSON reference files"""

import json
import os
from pathlib import Path
from typing import Dict, List
from collections import OrderedDict


class TemplateBuilder:
    """Build templates from JSON reference files"""
    
    def build_templates_from_pairs(self, pairs_dir: str, output_dir: str):
        """
        Build templates from PDF/JSON pairs directory.
        
        Args:
            pairs_dir: Directory containing PDF/JSON pairs
            output_dir: Directory to save templates
        """
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        # Find all JSON files
        pairs_path = Path(pairs_dir)
        json_files = list(pairs_path.glob("*.json"))
        
        if not json_files:
            raise ValueError(f"No JSON files found in {pairs_dir}")
        
        print(f"Found {len(json_files)} JSON reference files")
        
        # Group by profile (for now, create a single template)
        # In production, you could detect profile from PDF and group accordingly
        all_jsons = []
        
        for json_file in json_files:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f, object_pairs_hook=OrderedDict)
                all_jsons.append(data)
        
        # Build a generic template from the first JSON
        # (In a more sophisticated version, you'd merge common structures)
        if all_jsons:
            template = all_jsons[0]  # Use first as template
            
            # Save template
            template_path = os.path.join(output_dir, "default_template.json")
            with open(template_path, 'w', encoding='utf-8') as f:
                json.dump(template, f, ensure_ascii=False, indent=2)
            
            print(f"Template saved to {template_path}")
        
        return output_dir
    
    def load_template(self, template_path: str) -> OrderedDict:
        """
        Load template from file.
        
        Args:
            template_path: Path to template JSON file
            
        Returns:
            Template as OrderedDict
        """
        with open(template_path, 'r', encoding='utf-8') as f:
            return json.load(f, object_pairs_hook=OrderedDict)


def build_templates(pairs_dir: str, output_dir: str):
    """
    Convenience function to build templates.
    
    Args:
        pairs_dir: Directory containing PDF/JSON pairs
        output_dir: Directory to save templates
    """
    builder = TemplateBuilder()
    return builder.build_templates_from_pairs(pairs_dir, output_dir)
