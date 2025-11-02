"""
Core functionality tests
"""

import pytest
from src.core.transcript_parser import MeetingTranscript
from src.core.llm_analysis_engine import LLMInclusivityAnalyzer
from src.utils.config_loader import ConfigLoader

def test_transcript_parsing():
    """Test transcript parsing functionality"""
    sample_transcript = """
    Alex: Let's begin the meeting.
    Sam: I have the project updates ready.
    Taylor: Can I share my thoughts on this?
    Alex: (interrupting) Let Sam finish first.
    """
    
    transcript = MeetingTranscript(sample_transcript)
    
    assert len(transcript.turns) == 4
    assert len(transcript.participants) == 3
    assert "Alex" in transcript.participants
    assert "Sam" in transcript.participants
    assert "Taylor" in transcript.participants

def test_speaking_time_distribution():
    """Test speaking time calculation"""
    sample_transcript = """
    Alex: Hello.
    Sam: Hi there.
    Alex: Let's start.
    """
    
    transcript = MeetingTranscript(sample_transcript)
    distribution = transcript.get_speaking_time_distribution()
    
    assert isinstance(distribution, dict)
    assert "Alex" in distribution
    assert "Sam" in distribution
    total = sum(distribution.values())
    assert 99 <= total <= 101

def test_interruption_analysis():
    """Test interruption detection"""
    sample_transcript = """
    Alex: I think we should...
    Sam: (interrupting) No, that won't work.
    Taylor: Let's consider both options.
    """
    
    transcript = MeetingTranscript(sample_transcript)
    interruptions = transcript.get_interruption_analysis()
    
    assert interruptions["total_interruptions"] >= 1
    assert "Sam" in interruptions["interruptions_by_speaker"]

@pytest.mark.asyncio
async def test_analyzer_initialization():
    """Test analyzer initialization"""
    sample_transcript = """
    Alex: Test meeting.
    Sam: Testing analysis.
    """
    
    transcript = MeetingTranscript(sample_transcript)
    config = ConfigLoader.load_config()
    analyzer = LLMInclusivityAnalyzer(transcript, config)
    
    assert analyzer.transcript == transcript
    assert analyzer.config == config