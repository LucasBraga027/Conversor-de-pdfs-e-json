"""Repair Loop - Iterative correction with LLM"""

import json
from typing import Dict, Tuple
from collections import OrderedDict

from ..llm.client import LLMClient
from ..validation.diff_generator import DiffGenerator
from ..prompts import PROMPT_BASE, PROMPT_REPAIR


class RepairLoop:
    """Iterative correction loop to achieve exact match"""
    
    def __init__(self, llm_client: LLMClient, max_attempts: int = 5):
        """
        Initialize repair loop.
        
        Args:
            llm_client: LLM client for generation
            max_attempts: Maximum repair attempts
        """
        self.llm_client = llm_client
        self.max_attempts = max_attempts
        self.diff_generator = DiffGenerator()
    
    def extract_and_repair(
        self, 
        pdf_text: str, 
        template: Dict,
        reference: Dict = None
    ) -> Tuple[Dict, bool, List[Dict]]:
        """
        Extract JSON from PDF text and repair until it matches.
        
        Args:
            pdf_text: Extracted PDF text
            template: JSON template to follow
            reference: Optional reference JSON for exact matching
            
        Returns:
            Tuple of (final_json, success, remaining_diffs)
        """
        # Initial extraction
        current_json = self._generate_json(pdf_text, template)
        
        if current_json is None:
            return None, False, [{"error": "Failed to parse initial JSON"}]
        
        # If no reference, just return the generated JSON
        if reference is None:
            return current_json, True, []
        
        # Compare with reference
        diffs = self.diff_generator.generate_diff(reference, current_json)
        
        # If perfect match, we're done
        if not diffs:
            return current_json, True, []
        
        # Repair loop
        for attempt in range(self.max_attempts):
            print(f"  Repair attempt {attempt + 1}/{self.max_attempts} ({len(diffs)} errors)")
            
            # Generate repair prompt
            repaired_json = self._repair_json(current_json, diffs)
            
            if repaired_json is None:
                print(f"  Failed to parse repaired JSON on attempt {attempt + 1}")
                continue
            
            current_json = repaired_json
            
            # Check if fixed
            diffs = self.diff_generator.generate_diff(reference, current_json)
            
            if not diffs:
                print(f"  ✓ Perfect match achieved on attempt {attempt + 1}")
                return current_json, True, []
        
        # Failed to achieve perfect match
        print(f"  ✗ Failed to achieve perfect match after {self.max_attempts} attempts")
        return current_json, False, diffs
    
    def _generate_json(self, pdf_text: str, template: Dict) -> Dict:
        """Generate initial JSON from PDF text"""
        # Format template as JSON string
        template_str = json.dumps(template, ensure_ascii=False, indent=2)
        
        # Create prompt
        prompt = PROMPT_BASE.format(
            template=template_str,
            pdf_text=pdf_text[:15000]  # Limit text length to avoid token limits
        )
        
        # Generate
        try:
            response = self.llm_client.generate(prompt, temperature=0.0)
            
            # Try to parse JSON from response
            json_data = self._extract_json_from_response(response)
            
            return json_data
        
        except Exception as e:
            print(f"Error generating JSON: {str(e)}")
            return None
    
    def _repair_json(self, original_json: Dict, diffs: List[Dict]) -> Dict:
        """Repair JSON based on diffs"""
        # Format diffs for prompt
        diff_str = self.diff_generator.format_diff_for_prompt(diffs)
        
        # Format original JSON
        original_str = json.dumps(original_json, ensure_ascii=False, indent=2)
        
        # Create repair prompt
        prompt = PROMPT_REPAIR.format(
            original_json=original_str,
            diff=diff_str
        )
        
        # Generate repair
        try:
            response = self.llm_client.generate(prompt, temperature=0.0)
            
            # Parse repaired JSON
            json_data = self._extract_json_from_response(response)
            
            return json_data
        
        except Exception as e:
            print(f"Error repairing JSON: {str(e)}")
            return None
    
    def _extract_json_from_response(self, response: str) -> Dict:
        """Extract JSON from LLM response (handles markdown code blocks)"""
        # Remove markdown code blocks if present
        response = response.strip()
        
        if response.startswith("```"):
            # Find the JSON content between code blocks
            lines = response.split("\n")
            json_lines = []
            in_code_block = False
            
            for line in lines:
                if line.startswith("```"):
                    in_code_block = not in_code_block
                    continue
                
                if in_code_block:
                    json_lines.append(line)
            
            response = "\n".join(json_lines)
        
        # Parse JSON
        try:
            return json.loads(response, object_pairs_hook=OrderedDict)
        except json.JSONDecodeError as e:
            print(f"JSON parse error: {str(e)}")
            print(f"Response preview: {response[:500]}")
            return None
