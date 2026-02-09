"""Abstract LLM Client Interface"""

from abc import ABC, abstractmethod


class LLMClient(ABC):
    """Abstract base class for LLM clients"""
    
    @abstractmethod
    def generate(self, prompt: str, temperature: float = 0.0) -> str:
        """
        Generate text from the LLM.
        
        Args:
            prompt: The input prompt
            temperature: Sampling temperature (0.0 for deterministic)
            
        Returns:
            Generated text response
        """
        pass
