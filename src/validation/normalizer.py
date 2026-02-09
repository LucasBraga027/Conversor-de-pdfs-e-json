"""Data Normalization for Debenture Fields"""

import re
from datetime import datetime
from typing import Any


class Normalizer:
    """Normalize extracted values to match dataset format"""
    
    @staticmethod
    def normalize_date_iso(date_str: str) -> str:
        """
        Normalize date to ISO format: YYYY-MM-DDT00:00:00.000Z
        
        Args:
            date_str: Date string in various formats
            
        Returns:
            ISO formatted date string
        """
        if not date_str or date_str in ["", "-", None]:
            return ""
        
        # Try to parse common date formats
        formats = [
            "%d/%m/%Y",
            "%d-%m-%Y",
            "%Y-%m-%d",
            "%d.%m.%Y"
        ]
        
        for fmt in formats:
            try:
                dt = datetime.strptime(date_str.strip(), fmt)
                return dt.strftime("%Y-%m-%dT00:00:00.000Z")
            except ValueError:
                continue
        
        # If already in ISO format, return as is
        if "T" in date_str and "Z" in date_str:
            return date_str
        
        return date_str  # Return original if can't parse
    
    @staticmethod
    def normalize_date_br(date_str: str) -> str:
        """
        Normalize date to Brazilian format: DD/MM/YYYY
        
        Args:
            date_str: Date string in various formats
            
        Returns:
            Brazilian formatted date string
        """
        if not date_str or date_str in ["", "-", None]:
            return ""
        
        # Try to parse common date formats
        formats = [
            "%Y-%m-%d",
            "%d-%m-%Y",
            "%d.%m.%Y"
        ]
        
        for fmt in formats:
            try:
                dt = datetime.strptime(date_str.strip(), fmt)
                return dt.strftime("%d/%m/%Y")
            except ValueError:
                continue
        
        # If already in DD/MM/YYYY format, return as is
        if re.match(r"\d{2}/\d{2}/\d{4}", date_str):
            return date_str
        
        return date_str  # Return original if can't parse
    
    @staticmethod
    def normalize_number(value: Any) -> float:
        """
        Normalize number to float with dot, no thousand separator.
        
        Args:
            value: Number in various formats
            
        Returns:
            Float value
        """
        if value is None or value == "" or value == "-":
            return None
        
        if isinstance(value, (int, float)):
            return float(value)
        
        # Remove thousand separators and convert comma to dot
        value_str = str(value).strip()
        value_str = value_str.replace(".", "")  # Remove thousand separator
        value_str = value_str.replace(",", ".")  # Convert decimal comma to dot
        
        try:
            return float(value_str)
        except ValueError:
            return None
    
    @staticmethod
    def normalize_percentage(value: Any) -> float:
        """
        Normalize percentage to float (1,90% -> 1.9).
        
        Args:
            value: Percentage in various formats
            
        Returns:
            Float value without % symbol
        """
        if value is None or value == "" or value == "-":
            return None
        
        if isinstance(value, (int, float)):
            return float(value)
        
        # Remove % symbol and convert
        value_str = str(value).strip()
        value_str = value_str.replace("%", "")
        value_str = value_str.replace(",", ".")
        
        try:
            return float(value_str)
        except ValueError:
            return None
    
    @staticmethod
    def normalize_percentage_agenda(value: Any) -> str:
        """
        Normalize percentage for agenda: string with comma, preserve decimals.
        
        Args:
            value: Percentage in various formats
            
        Returns:
            String with comma decimal separator
        """
        if value is None or value == "" or value == "-":
            return ""
        
        # If already a string with comma, return as is
        if isinstance(value, str) and "," in value:
            # Remove % if present
            return value.replace("%", "").strip()
        
        # Convert to float first, then to string with comma
        if isinstance(value, str):
            value = value.replace("%", "").replace(".", ",")
            return value.strip()
        
        # If numeric, convert to string with comma
        value_str = str(float(value))
        value_str = value_str.replace(".", ",")
        
        return value_str
