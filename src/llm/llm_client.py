"""
Abstract base class and factory for LLM clients
"""

from abc import ABC, abstractmethod
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)

class LLMClient(ABC):
    """Abstract base class for LLM clients"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.api_key = None
        self.model = config.get('model', 'deepseek-chat')
        self.max_tokens = config.get('max_tokens', 1000)
        self.temperature = config.get('temperature', 0.1)
        self.base_url = config.get('base_url', '')
    
    @abstractmethod
    async def analyze_content(self, prompt: str) -> str:
        """Analyze content and return response"""
        pass
    
    @abstractmethod
    async def is_available(self) -> bool:
        """Check if the LLM service is available"""
        pass

class LLMClientFactory:
    """Factory for creating LLM clients based on configuration"""
    
    @staticmethod
    def create_client(config: Dict[str, Any]) -> LLMClient:
        provider = config.get('provider', 'deepseek').lower()
        
        if provider == 'openai':
            from .openai_client import OpenAIClient
            return OpenAIClient(config)
        elif provider == 'deepseek':
            from .deepseek_client import DeepSeekClient
            return DeepSeekClient(config)
        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")
    
    @staticmethod
    def get_available_providers() -> list:
        """Get list of available LLM providers"""
        return ['deepseek', 'openai']  # DeepSeek first as default