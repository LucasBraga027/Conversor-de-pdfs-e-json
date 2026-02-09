"""Profile Detection for Debenture Documents"""

import re
from typing import Literal


ProfileType = Literal["AUT", "DISPENSA", "LEGACY"]


class ProfileDetector:
    """Detect document profile from PDF text"""
    
    # Keywords for each profile
    AUT_KEYWORDS = [
        r"\bAUT\b",
        r"\bDEB\b", 
        r"\bPRI\b",
        r"DEBÊNTURE",
        r"DEBENTURE"
    ]
    
    DISPENSA_KEYWORDS = [
        r"DISPENSA.*ICVM.*476",
        r"ICVM.*476.*DISPENSA",
        r"INSTRUÇÃO.*476"
    ]
    
    def detect_profile(self, pdf_text: str) -> ProfileType:
        """
        Detect document profile from text.
        
        Args:
            pdf_text: Extracted PDF text
            
        Returns:
            Profile type: "AUT", "DISPENSA", or "LEGACY"
        """
        text_upper = pdf_text.upper()
        
        # Check for DISPENSA first (more specific)
        for pattern in self.DISPENSA_KEYWORDS:
            if re.search(pattern, text_upper, re.IGNORECASE):
                return "DISPENSA"
        
        # Check for AUT/DEB/PRI
        for pattern in self.AUT_KEYWORDS:
            if re.search(pattern, text_upper):
                return "AUT"
        
        # Default to LEGACY
        return "LEGACY"


def detect_profile(pdf_text: str) -> ProfileType:
    """
    Convenience function to detect profile.
    
    Args:
        pdf_text: Extracted PDF text
        
    Returns:
        Profile type
    """
    detector = ProfileDetector()
    return detector.detect_profile(pdf_text)
