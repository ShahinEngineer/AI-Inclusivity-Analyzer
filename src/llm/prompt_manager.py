"""
Prompt management and template system for LLM analysis
"""

from typing import Dict, Any
import json

class PromptManager:
    """Manages prompts and templates for different analysis types"""
    
    def __init__(self):
        self.templates = self._load_templates()
    
    def _load_templates(self) -> Dict[str, Any]:
        """Load prompt templates"""
        return {
            'comprehensive_analysis': """
            Analyze this meeting transcript for inclusivity dynamics:

            {transcript}

            Provide a comprehensive analysis including:
            1. Speaking time distribution insights
            2. Participation patterns
            3. Interruption analysis
            4. Potential bias indicators
            5. Recommendations for improvement

            Format as JSON with keys: summary, insights, concerns, recommendations.
            """,
            
            'real_time_alert': """
            Analyze this recent conversation turn for potential inclusivity issues:

            Speaker: {speaker}
            Dialogue: {dialogue}
            Context: {context}

            Should this raise an alert? Consider:
            - Microaggressions
            - Exclusionary language
            - Dominating behavior
            - Interruption patterns

            Respond with JSON: {{"alert": boolean, "reason": string, "suggestion": string}}
            """,
            
            'microaggression_detection': """
            Identify potential microaggressions in this text:

            {text}

            Look for:
            - Assumptions based on identity
            - Backhanded compliments
            - Dismissive language
            - Stereotyping

            Respond with JSON array of detected instances.
            """
        }
    
    def get_prompt(self, template_name: str, **kwargs) -> str:
        """Get formatted prompt for template"""
        template = self.templates.get(template_name, '')
        return template.format(**kwargs)
    
    def validate_response_format(self, response: str, expected_format: str) -> bool:
        """Validate that LLM response matches expected format"""
        try:
            if expected_format == 'json':
                json.loads(response)
                return True
            return True  # For non-JSON formats, basic validation
        except:
            return False