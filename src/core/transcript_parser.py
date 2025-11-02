"""
Transcript parsing and basic analysis functionality
"""

import re
import logging
from typing import List, Dict, Any
from dataclasses import dataclass
from collections import defaultdict, Counter

logger = logging.getLogger(__name__)

@dataclass
class TranscriptTurn:
    """Represents a single turn in a conversation"""
    speaker: str
    text: str
    turn_number: int
    interrupted: bool = False
    duration_estimate: float = 0.0

class MeetingTranscript:
    """Parses and analyzes meeting transcripts"""
    
    def __init__(self, raw_text: str):
        self.raw_text = raw_text.strip()
        self.turns: List[TranscriptTurn] = []
        self.participants = set()
        self._parse_transcript()
    
    def _parse_transcript(self) -> None:
        """Parse raw transcript text into structured turns"""
        try:
            lines = self.raw_text.split('\n')
            turn_number = 0
            
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                
                # Look for patterns like "Speaker: text" or "SPEAKER text"
                match = re.match(r'^([A-Za-z\s]+)(?::\s*|\s+)(.+)$', line)
                if match:
                    speaker = match.group(1).strip()
                    text = match.group(2).strip()
                    
                    # Check for interruption indicators
                    interrupted = any(indicator in text.lower() for indicator in 
                                    ['(interrupting)', '(cutting in)', 'cuts in'])
                    
                    # Clean text by removing interruption markers
                    clean_text = re.sub(r'\(interrupting\)|\(cutting in\)', '', text, flags=re.IGNORECASE).strip()
                    
                    # Estimate duration based on word count
                    word_count = len(clean_text.split())
                    duration_estimate = max(2.0, word_count * 0.5)  # 0.5 seconds per word, minimum 2 seconds
                    
                    turn = TranscriptTurn(
                        speaker=speaker,
                        text=clean_text,
                        turn_number=turn_number,
                        interrupted=interrupted,
                        duration_estimate=duration_estimate
                    )
                    
                    self.turns.append(turn)
                    self.participants.add(speaker)
                    turn_number += 1
                    
        except Exception as e:
            logger.error(f"Failed to parse transcript: {e}")
            raise
    
    def get_speaking_time_distribution(self) -> Dict[str, float]:
        """Calculate speaking time distribution among participants"""
        if not self.turns:
            return {}
        
        total_duration = sum(turn.duration_estimate for turn in self.turns)
        speaker_durations = defaultdict(float)
        
        for turn in self.turns:
            speaker_durations[turn.speaker] += turn.duration_estimate
        
        # Convert to percentages
        distribution = {}
        for speaker, duration in speaker_durations.items():
            distribution[speaker] = round((duration / total_duration) * 100, 1)
        
        return dict(sorted(distribution.items(), key=lambda x: x[1], reverse=True))
    
    def get_interruption_analysis(self) -> Dict[str, Any]:
        """Analyze interruption patterns"""
        interruptions_by_speaker = defaultdict(int)
        total_interruptions = 0
        
        for turn in self.turns:
            if turn.interrupted:
                interruptions_by_speaker[turn.speaker] += 1
                total_interruptions += 1
        
        return {
            'total_interruptions': total_interruptions,
            'interruptions_by_speaker': dict(interruptions_by_speaker),
            'interruption_rate': round(total_interruptions / len(self.turns) * 100, 1) if self.turns else 0
        }
    
    def get_turn_analysis(self) -> Dict[str, Any]:
        """Analyze turn-taking patterns"""
        if not self.turns:
            return {}
        
        turns_by_speaker = Counter(turn.speaker for turn in self.turns)
        total_turns = len(self.turns)
        
        turn_distribution = {}
        for speaker, count in turns_by_speaker.items():
            turn_distribution[speaker] = round((count / total_turns) * 100, 1)
        
        # Calculate turn sequence patterns
        speaker_sequence = [turn.speaker for turn in self.turns]
        unique_sequence = len(set(speaker_sequence)) / len(speaker_sequence) if speaker_sequence else 0
        
        return {
            'turns_by_speaker': dict(turns_by_speaker),
            'turn_distribution': turn_distribution,
            'total_turns': total_turns,
            'sequence_diversity': round(unique_sequence, 3)
        }
    
    def get_participant_statistics(self) -> Dict[str, Any]:
        """Get comprehensive participant statistics"""
        speaking_time = self.get_speaking_time_distribution()
        turn_analysis = self.get_turn_analysis()
        interruption_analysis = self.get_interruption_analysis()
        
        return {
            'participants': list(self.participants),
            'total_participants': len(self.participants),
            'speaking_time_distribution': speaking_time,
            'turn_distribution': turn_analysis.get('turn_distribution', {}),
            'interruption_analysis': interruption_analysis
        }