"""PDF Text Extraction with OCR Fallback"""

import os
from typing import Dict
import pdfplumber
from pdf2image import convert_from_path
import pytesseract


class PDFExtractor:
    """Extract text from PDFs with automatic OCR fallback"""
    
    def __init__(self, min_text_length: int = 100, cid_threshold: float = 0.05):
        """
        Initialize PDF extractor.
        
        Args:
            min_text_length: Minimum text length to consider extraction successful
            cid_threshold: Maximum ratio of (cid:...) markers before triggering OCR
        """
        self.min_text_length = min_text_length
        self.cid_threshold = cid_threshold
        
        # Set tesseract path from environment if available
        tesseract_path = os.getenv("TESSERACT_PATH")
        if tesseract_path:
            pytesseract.pytesseract.tesseract_cmd = tesseract_path
    
    def extract_text(self, pdf_path: str, force_ocr: bool = False) -> Dict:
        """
        Extract text from PDF with automatic OCR fallback.
        
        Args:
            pdf_path: Path to PDF file
            force_ocr: Force OCR even if text extraction works
            
        Returns:
            Dictionary with:
                - text: Extracted text
                - metadata: Dict with used_ocr, page_count, extraction_method
        """
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF not found: {pdf_path}")
        
        # Try text extraction first (unless forced OCR)
        if not force_ocr:
            text, page_count = self._extract_with_pdfplumber(pdf_path)
            
            # Check if extraction was successful
            if self._is_extraction_good(text):
                return {
                    "text": text,
                    "metadata": {
                        "used_ocr": False,
                        "page_count": page_count,
                        "extraction_method": "pdfplumber"
                    }
                }
        
        # Fall back to OCR
        text, page_count = self._extract_with_ocr(pdf_path)
        
        return {
            "text": text,
            "metadata": {
                "used_ocr": True,
                "page_count": page_count,
                "extraction_method": "ocr"
            }
        }
    
    def _extract_with_pdfplumber(self, pdf_path: str) -> tuple[str, int]:
        """Extract text using pdfplumber"""
        text_parts = []
        page_count = 0
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                page_count = len(pdf.pages)
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(page_text)
        except Exception as e:
            raise RuntimeError(f"pdfplumber extraction failed: {str(e)}")
        
        return "\n\n".join(text_parts), page_count
    
    def _extract_with_ocr(self, pdf_path: str) -> tuple[str, int]:
        """Extract text using OCR (pdf2image + pytesseract)"""
        try:
            # Convert PDF to images
            images = convert_from_path(pdf_path)
            page_count = len(images)
            
            # OCR each page
            text_parts = []
            for image in images:
                page_text = pytesseract.image_to_string(image, lang='por')
                if page_text.strip():
                    text_parts.append(page_text)
            
            return "\n\n".join(text_parts), page_count
        
        except Exception as e:
            raise RuntimeError(f"OCR extraction failed: {str(e)}")
    
    def _is_extraction_good(self, text: str) -> bool:
        """Check if text extraction was successful"""
        # Check minimum length
        if len(text) < self.min_text_length:
            return False
        
        # Check for excessive (cid:...) markers (indicates encoding issues)
        cid_count = text.count("(cid:")
        total_chars = len(text)
        
        if total_chars > 0 and (cid_count / total_chars) > self.cid_threshold:
            return False
        
        return True


def extract_text(pdf_path: str, force_ocr: bool = False) -> Dict:
    """
    Convenience function to extract text from PDF.
    
    Args:
        pdf_path: Path to PDF file
        force_ocr: Force OCR even if text extraction works
        
    Returns:
        Dictionary with text and metadata
    """
    extractor = PDFExtractor()
    return extractor.extract_text(pdf_path, force_ocr)
