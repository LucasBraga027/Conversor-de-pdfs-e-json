"""Test Profile Detection"""

import pytest
from src.extraction.profile_detector import ProfileDetector


class TestProfileDetector:
    """Test document profile detection"""
    
    def test_detect_aut_profile(self):
        """Test AUT profile detection"""
        detector = ProfileDetector()
        
        text = "Este documento contém informações sobre DEB e AUT"
        profile = detector.detect_profile(text)
        assert profile == "AUT"
    
    def test_detect_dispensa_profile(self):
        """Test DISPENSA profile detection"""
        detector = ProfileDetector()
        
        text = "Este documento é uma DISPENSA ICVM 476/09"
        profile = detector.detect_profile(text)
        assert profile == "DISPENSA"
    
    def test_detect_legacy_profile(self):
        """Test LEGACY profile (default)"""
        detector = ProfileDetector()
        
        text = "Este é um documento genérico sem palavras-chave específicas"
        profile = detector.detect_profile(text)
        assert profile == "LEGACY"
    
    def test_dispensa_priority(self):
        """Test that DISPENSA has priority over AUT"""
        detector = ProfileDetector()
        
        text = "DEB com DISPENSA ICVM 476"
        profile = detector.detect_profile(text)
        assert profile == "DISPENSA"
