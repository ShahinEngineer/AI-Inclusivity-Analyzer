"""
DeepSeek API client implementation
"""

import os
import logging
from typing import Dict, Any
import aiohttp
from .llm_client import LLMClient

logger = logging.getLogger(__name__)

class DeepSeekClient(LLMClient):
    """DeepSeek API client implementation"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.api_key = os.getenv('DEEPSEEK_API_KEY')
        self.base_url = config.get('base_url', 'https://api.deepseek.com/v1')
        
        if not self.api_key:
            logger.warning("DEEPSEEK_API_KEY not found in environment variables")
    
    async def analyze_content(self, prompt: str) -> str:
        """Analyze content using DeepSeek API"""
        if not self.api_key:
            logger.error("DeepSeek API key not configured")
            return "DeepSeek API key not configured. Please set DEEPSEEK_API_KEY environment variable."
        
        try:
            logger.debug("Sending request to DeepSeek API")
            
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}"
            }
            
            payload = {
                "model": self.model,
                "messages": [
                    {
                        "role": "system",
                        "content": "You are an expert in analyzing meeting dynamics and inclusivity. Provide thoughtful, balanced analysis. Always respond with valid JSON when requested."
                    },
                    {
                        "role": "user", 
                        "content": prompt
                    }
                ],
                "max_tokens": self.max_tokens,
                "temperature": self.temperature,
                "stream": False
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.base_url}/chat/completions",
                    headers=headers,
                    json=payload
                ) as response:
                    if response.status == 200:
                        result = await response.json()
                        content = result['choices'][0]['message']['content']
                        logger.debug("DeepSeek API request successful")
                        return content or "No response received"
                    else:
                        error_text = await response.text()
                        logger.error(f"DeepSeek API request failed: {response.status} - {error_text}")
                        return f"API request failed with status {response.status}"
            
        except Exception as e:
            logger.error(f"DeepSeek API request failed: {e}")
            return f"Analysis failed: {str(e)}"
    
    async def is_available(self) -> bool:
        """Check if DeepSeek API is available"""
        if not self.api_key:
            return False
        
        try:
            # Simple test request
            headers = {
                "Authorization": f"Bearer {self.api_key}"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"{self.base_url}/models",
                    headers=headers
                ) as response:
                    return response.status == 200
        except Exception as e:
            logger.warning(f"DeepSeek API availability check failed: {e}")
            return False