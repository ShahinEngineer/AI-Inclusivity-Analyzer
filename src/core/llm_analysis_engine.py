"""
Core LLM analysis engine for meeting inclusivity analysis
"""

import logging
import json
from typing import Dict, List, Any, Optional

from src.llm.llm_client import LLMClientFactory
from src.core.transcript_parser import MeetingTranscript
from src.core.microaggression_detector import MicroaggressionDetector

logger = logging.getLogger(__name__)

class LLMInclusivityAnalyzer:
    """Main analysis engine using LLM for comprehensive inclusivity analysis"""
    
    def __init__(self, transcript: MeetingTranscript, config: Dict[str, Any]):
        self.transcript = transcript
        self.config = config
        self.llm_client = LLMClientFactory.create_client(config)
        self.detector = MicroaggressionDetector(config)
        self.analysis_results = {}
    
    async def analyze_comprehensive(self) -> Dict[str, Any]:
        """Perform comprehensive inclusivity analysis"""
        try:
            logger.info("Starting comprehensive analysis")
            
            # Traditional metrics
            traditional_metrics = self._calculate_traditional_metrics()
            
            # LLM-powered analysis
            llm_analysis = await self._perform_llm_analysis()
            
            # Microaggression detection
            microaggressions = await self.detector.detect_microaggressions(
                self.transcript
            )
            
            # Combine results
            comprehensive_analysis = {
                **traditional_metrics,
                **llm_analysis,
                'microaggressions': microaggressions,
                'inclusivity_score': self._calculate_overall_score(
                    traditional_metrics, llm_analysis, microaggressions
                )
            }
            
            self.analysis_results = comprehensive_analysis
            logger.info("Comprehensive analysis completed")
            return comprehensive_analysis
            
        except Exception as e:
            logger.error(f"Comprehensive analysis failed: {e}")
            raise
    
    def _calculate_traditional_metrics(self) -> Dict[str, Any]:
        """Calculate traditional meeting metrics"""
        try:
            speaking_time = self.transcript.get_speaking_time_distribution()
            interruptions = self.transcript.get_interruption_analysis()
            turn_analysis = self.transcript.get_turn_analysis()
            
            return {
                'speaking_time_distribution': speaking_time,
                'interruption_analysis': interruptions,
                'turn_analysis': turn_analysis,
                'participant_count': len(self.transcript.participants),
                'meeting_duration_turns': len(self.transcript.turns),
                'unique_speakers': len(self.transcript.participants)
            }
        except Exception as e:
            logger.error(f"Traditional metrics calculation failed: {e}")
            return {}
    
    async def _perform_llm_analysis(self) -> Dict[str, Any]:
        """Perform LLM-powered analysis of meeting dynamics"""
        try:
            prompt = self._build_analysis_prompt()
            response = await self.llm_client.analyze_content(prompt)
            
            return self._parse_llm_response(response)
            
        except Exception as e:
            logger.error(f"LLM analysis failed: {e}")
            return {
                'summary': 'LLM analysis unavailable due to technical issues',
                'key_insights': ['Unable to generate insights at this time'],
                'recommendations': ['Please try again later or check your API configuration']
            }
    
    def _build_analysis_prompt(self) -> str:
        """Build prompt for LLM analysis"""
        participants = ", ".join(self.transcript.participants)
        total_turns = len(self.transcript.turns)
        
        return f"""
        Analyze this meeting transcript for inclusivity, participation patterns, and potential biases:

        PARTICIPANTS: {participants}
        TOTAL TURNS: {total_turns}
        TRANSCRIPT:
        {self.transcript.raw_text}

        Please provide a JSON response with:
        1. "summary": A brief summary of participation dynamics and inclusivity
        2. "key_insights": 3-5 key insights about speaking time distribution, interruptions, and inclusion
        3. "recommendations": 3-5 specific recommendations for improving meeting inclusivity
        4. "concerns": Any concerning patterns or potential biases observed

        Format your response as valid JSON.
        """
    
    def _parse_llm_response(self, response: str) -> Dict[str, Any]:
        """Parse LLM response into structured data"""
        try:
            # Try to parse as JSON
            if response.strip().startswith('{'):
                parsed = json.loads(response)
                return {
                    'summary': parsed.get('summary', 'No summary provided'),
                    'key_insights': parsed.get('key_insights', []),
                    'recommendations': parsed.get('recommendations', []),
                    'concerns': parsed.get('concerns', [])
                }
            else:
                # Fallback for non-JSON responses
                return {
                    'summary': response[:500] + '...' if len(response) > 500 else response,
                    'key_insights': ['Review transcript manually for detailed insights'],
                    'recommendations': ['Consider implementing structured turn-taking'],
                    'concerns': ['Unable to automatically detect specific concerns']
                }
        except json.JSONDecodeError:
            logger.warning("LLM response was not valid JSON, using fallback")
            return {
                'summary': 'Analysis completed with basic insights',
                'key_insights': ['Automated analysis available', 'Review speaking time distribution'],
                'recommendations': ['Ensure balanced participation', 'Monitor interruption patterns'],
                'concerns': []
            }
    
    def _calculate_overall_score(self, traditional: Dict, llm: Dict, microaggressions: Dict) -> float:
        """Calculate overall inclusivity score (0-10)"""
        try:
            base_score = 7.0
            
            # Adjust based on speaking time balance
            speaking_dist = traditional.get('speaking_time_distribution', {})
            if speaking_dist:
                max_share = max(speaking_dist.values()) if speaking_dist.values() else 0
                if max_share > 60:  # If someone speaks more than 60%
                    base_score -= 1.5
                elif max_share < 40:  # Good balance
                    base_score += 0.5
            
            # Adjust based on interruptions
            interruptions = traditional.get('interruption_analysis', {})
            total_interruptions = interruptions.get('total_interruptions', 0)
            if total_interruptions > 5:
                base_score -= 1.0
            elif total_interruptions == 0:
                base_score += 0.5
            
            # Adjust based on microaggressions
            micro_count = microaggressions.get('total_count', 0)
            if micro_count > 0:
                base_score -= min(2.0, micro_count * 0.5)
            
            return max(0.0, min(10.0, base_score))
            
        except Exception as e:
            logger.error(f"Score calculation failed: {e}")
            return 5.0  # Default neutral score