"""Test PDF Extraction"""

import pytest
from src.extraction.pdf_extractor import PDFExtractor


def test_pdf_extractor_initialization():
    """Test that PDFExtractor initializes correctly"""
    extractor = PDFExtractor(min_text_length=100, cid_threshold=0.05)
    
    assert extractor.min_text_length == 100
    assert extractor.cid_threshold == 0.05


def test_is_extraction_good():
    """Test extraction quality check"""
    extractor = PDFExtractor(min_text_length=50, cid_threshold=0.1)
    
    # Good extraction
    assert extractor._is_extraction_good("This is a long enough text with good content")
    
    # Too short
    assert not extractor._is_extraction_good("Short")
    
    # Too many CID markers
    bad_text = "(cid:1)" * 100 + "text" * 10
    assert not extractor._is_extraction_good(bad_text)


# Note: Full PDF extraction tests would require sample PDF files
# Add more tests as needed with actual PDF samples
