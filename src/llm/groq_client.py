"""Groq LLM Client Implementation"""

import os
from groq import Groq
from .client import LLMClient


class GroqClient(LLMClient):
    """Groq LLM client implementation"""
    
    def __init__(self, api_key: str = None, model: str = "llama-3.3-70b-versatile"):
        """
        Initialize Groq client.
        
        Args:
            api_key: Groq API key (if None, reads from GROQ_API_KEY env var)
            model: Model to use (default: llama-3.3-70b-versatile)
        """
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("GROQ_API_KEY not found in environment variables")
        
        self.model = model
        self.client = Groq(api_key=self.api_key)
    
    def generate(self, prompt: str, temperature: float = 0.0) -> str:
        """
        Generate text using Groq API.
        
        Args:
            prompt: The input prompt
            temperature: Sampling temperature (0.0 for deterministic)
            
        Returns:
            Generated text response
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=temperature,
                max_tokens=8000,  # Sufficient for JSON responses
            )
            
            return response.choices[0].message.content
        
        except Exception as e:
            raise RuntimeError(f"Groq API error: {str(e)}")


def create_llm_client() -> LLMClient:
    """
    Factory function to create LLM client.
    
    Returns:
        Configured Groq LLM client
    """
    return GroqClient()
