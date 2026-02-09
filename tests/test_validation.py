"""Test Validation Modules"""

import pytest
from src.validation.normalizer import Normalizer
from src.validation.diff_generator import DiffGenerator


class TestNormalizer:
    """Test data normalization"""
    
    def test_normalize_date_iso(self):
        """Test ISO date normalization"""
        normalizer = Normalizer()
        
        # Brazilian to ISO
        result = normalizer.normalize_date_iso("15/01/2023")
        assert result == "2023-01-15T00:00:00.000Z"
        
        # Already ISO
        result = normalizer.normalize_date_iso("2023-01-15T00:00:00.000Z")
        assert result == "2023-01-15T00:00:00.000Z"
    
    def test_normalize_date_br(self):
        """Test Brazilian date normalization"""
        normalizer = Normalizer()
        
        # ISO to Brazilian
        result = normalizer.normalize_date_br("2023-01-15")
        assert result == "15/01/2023"
        
        # Already Brazilian
        result = normalizer.normalize_date_br("15/01/2023")
        assert result == "15/01/2023"
    
    def test_normalize_number(self):
        """Test number normalization"""
        normalizer = Normalizer()
        
        # String with thousand separator
        result = normalizer.normalize_number("1.000.000,50")
        assert result == 1000000.50
        
        # Already a number
        result = normalizer.normalize_number(1000000.50)
        assert result == 1000000.50
    
    def test_normalize_percentage(self):
        """Test percentage normalization"""
        normalizer = Normalizer()
        
        # String with %
        result = normalizer.normalize_percentage("1,90%")
        assert result == 1.9
        
        # Already a number
        result = normalizer.normalize_percentage(1.9)
        assert result == 1.9


class TestDiffGenerator:
    """Test diff generation"""
    
    def test_no_diff(self):
        """Test identical objects produce no diff"""
        generator = DiffGenerator()
        
        obj1 = {"name": "Test", "value": 123}
        obj2 = {"name": "Test", "value": 123}
        
        diffs = generator.generate_diff(obj1, obj2)
        assert len(diffs) == 0
    
    def test_value_diff(self):
        """Test value differences are detected"""
        generator = DiffGenerator()
        
        obj1 = {"name": "Test", "value": 123}
        obj2 = {"name": "Test", "value": 456}
        
        diffs = generator.generate_diff(obj1, obj2)
        assert len(diffs) == 1
        assert diffs[0]["path"] == "value"
        assert diffs[0]["expected"] == 123
        assert diffs[0]["got"] == 456
    
    def test_type_diff(self):
        """Test type differences are detected"""
        generator = DiffGenerator()
        
        obj1 = {"value": "123"}
        obj2 = {"value": 123}
        
        diffs = generator.generate_diff(obj1, obj2)
        assert len(diffs) == 1
        assert "Type mismatch" in diffs[0]["hint"]
