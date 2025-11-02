"""
Microaggression detection using pattern matching and LLM analysis
"""

import re
import logging
from typing import Dict, List, Any
from src.llm.llm_client import LLMClientFactory

logger = logging.getLogger(__name__)

class MicroaggressionDetector:
    """Detects potential microaggressions in meeting transcripts"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.llm_client = LLMClientFactory.create_client(config)
        
        # Common microaggression patterns (simplified for example)
        self.patterns = {
            'assumptions': [
                r'(you people|your kind|of course you)',
                r'(as a woman|as a man|because you\'re)',
                r'(you\'re very articulate for a|you speak so well for)'
            ],
            'dismissiveness': [
                r'(actually,|well actually|let me explain)',
                r'(mansplaining|mansplained)',
                r'(that\'s not what i meant|you\'re misunderstanding)'
            ],
            'stereotyping': [
                r'(all women are|all men are|typical)',
                r'(you must be good at|of course you can\'t)'
            ]
        }
    
    async def detect_microaggressions(self, transcript) -> Dict[str, Any]:
        """Detect potential microaggressions using pattern matching and LLM"""
        try:
            # Basic pattern matching
            pattern_matches = self._pattern_match(transcript.raw_text)
            
            # LLM-based analysis for more nuanced detection
            llm_analysis = await self._llm_microaggression_analysis(transcript.raw_text)
            
            return {
                'pattern_matches': pattern_matches,
                'llm_analysis': llm_analysis,
                'total_count': len(pattern_matches) + len(llm_analysis.get('detected_instances', [])),
                'confidence_level': 'medium'  # Could be calculated based on matches
            }
            
        except Exception as e:
            logger.error(f"Microaggression detection failed: {e}")
            return {
                'pattern_matches': [],
                'llm_analysis': {},
                'total_count': 0,
                'confidence_level': 'low',
                'error': str(e)
            }
    
    def _pattern_match(self, text: str) -> List[Dict[str, Any]]:
        """Basic pattern matching for common microaggression phrases"""
        matches = []
        text_lower = text.lower()
        
        for category, patterns in self.patterns.items():
            for pattern in patterns:
                pattern_matches = re.finditer(pattern, text_lower, re.IGNORECASE)
                for match in pattern_matches:
                    matches.append({
                        'category': category,
                        'text': match.group(0),
                        'position': match.start(),
                        'confidence': 'medium'
                    })
        
        return matches
    
    async def _llm_microaggression_analysis(self, text: str) -> Dict[str, Any]:
        """Use LLM for more nuanced microaggression detection"""
        try:
            prompt = f"""
            Analyze this meeting transcript for potential microaggressions, biased language, 
            or exclusionary patterns. Focus on subtle language patterns that might make 
            participants feel excluded, stereotyped, or undervalued.

            TRANSCRIPT:
            {text}

            Provide a JSON response with:
            - "detected_instances": array of potential microaggressions with context
            - "overall_assessment": brief summary of findings
            - "confidence": low/medium/high based on clarity of patterns

            Be careful to only flag clear patterns and avoid over-interpretation.
            """
            
            response = await self.llm_client.analyze_content(prompt)
            
            # Simplified parsing - in production, you'd want more robust JSON parsing
            return {
                'detected_instances': [],
                'overall_assessment': 'LLM analysis completed',
                'confidence': 'medium',
                'raw_response': response[:500]  # Truncate for storage
            }
            
        except Exception as e:
            logger.warning(f"LLM microaggression analysis failed: {e}")
            return {
                'detected_instances': [],
                'overall_assessment': 'Analysis unavailable',
                'confidence': 'low',
                'error': str(e)
            }