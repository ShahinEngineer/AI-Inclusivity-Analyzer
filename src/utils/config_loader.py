"""
Configuration loading and management
"""

import os
import yaml
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)

class ConfigLoader:
    """Loads and manages application configuration"""
    
    _config = None
    
    @classmethod
    def load_config(cls, config_path: str = None) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        if cls._config is not None:
            return cls._config
        
        if config_path is None:
            config_path = os.path.join(
                os.path.dirname(__file__), 
                '..', '..', 'config.yaml'
            )
        
        try:
            with open(config_path, 'r') as f:
                cls._config = yaml.safe_load(f)
            
            # Override with environment variables
            cls._override_with_env_vars()
            
            logger.info(f"Configuration loaded from {config_path}")
            return cls._config
            
        except Exception as e:
            logger.error(f"Failed to load configuration: {e}")
            return cls._get_default_config()
    
    @classmethod
    def _override_with_env_vars(cls):
        """Override configuration with environment variables"""
        if not cls._config:
            return
        
        # App settings
        if os.getenv('API_HOST'):
            cls._config['app']['host'] = os.getenv('API_HOST')
        if os.getenv('API_PORT'):
            cls._config['app']['port'] = int(os.getenv('API_PORT'))
        if os.getenv('DEBUG'):
            cls._config['app']['debug'] = os.getenv('DEBUG').lower() == 'true'
        
        # LLM provider preference
        if os.getenv('DEEPSEEK_API_KEY'):
            cls._config['llm']['provider'] = 'deepseek'
        elif os.getenv('OPENAI_API_KEY'):
            cls._config['llm']['provider'] = 'openai'
    
    @classmethod
    def _get_default_config(cls) -> Dict[str, Any]:
        """Get default configuration"""
        return {
            'app': {
                'name': 'Inclusivity Analyzer API',
                'version': '2.0.0',
                'debug': False,
                'host': '::',
                'port': 8000
            },
            'llm': {
                'provider': 'deepseek',
                'model': 'deepseek-chat',
                'max_tokens': 1000,
                'temperature': 0.1,
                'base_url': 'https://api.deepseek.com/v1'
            },
            'analysis': {
                'min_meeting_length': 5,
                'max_analysis_workers': 4,
                'alert_threshold': 0.7
            },
            'storage': {
                'data_dir': './data',
                'max_file_size': 10485760
            },
            'api': {
                'rate_limit': '100/minute',
                'cors_origins': ['http://localhost:3000']
            }
        }
    
    @classmethod
    def get_llm_config(cls) -> Dict[str, Any]:
        """Get LLM-specific configuration"""
        config = cls.load_config()
        return config.get('llm', {})
    
    @classmethod
    def get_api_config(cls) -> Dict[str, Any]:
        """Get API-specific configuration"""
        config = cls.load_config()
        return config.get('api', {})