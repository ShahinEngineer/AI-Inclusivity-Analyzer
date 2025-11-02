"""
OpenAI client implementation
"""

import os
import logging
from typing import Dict, Any
from openai import AsyncOpenAI
from .llm_client import LLMClient

logger = logging.getLogger(__name__)

class OpenAIClient(LLMClient):
    """OpenAI API client implementation"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.api_key = os.getenv('OPENAI_API_KEY')
        
        if not self.api_key:
            logger.warning("OPENAI_API_KEY not found in environment variables")
        
        self.client = AsyncOpenAI(api_key=self.api_key)
    
    async def analyze_content(self, prompt: str) -> str:
        """Analyze content using OpenAI API"""
        if not self.api_key:
            logger.error("OpenAI API key not configured")
            return "OpenAI API key not configured. Please set OPENAI_API_KEY environment variable."
        
        try:
            logger.debug("Sending request to OpenAI API")
            
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert in analyzing meeting dynamics and inclusivity. Provide thoughtful, balanced analysis."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
            
            result = response.choices[0].message.content
            logger.debug("OpenAI API request successful")
            return result or "No response received"
            
        except Exception as e:
            logger.error(f"OpenAI API request failed: {e}")
            return f"Analysis failed: {str(e)}"
    
    async def is_available(self) -> bool:
        """Check if OpenAI API is available"""
        if not self.api_key:
            return False
        
        try:
            # Simple test request
            await self.client.models.list()
            return True
        except Exception as e:
            logger.warning(f"OpenAI API availability check failed: {e}")
            return False