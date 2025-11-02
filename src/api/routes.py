"""
API routes for Inclusivity Analyzer
Designed for React frontend integration
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime
import logging

from src.core.llm_analysis_engine import LLMInclusivityAnalyzer
from src.core.transcript_parser import MeetingTranscript
from src.real_time.real_time_monitor import RealTimeMonitor
from src.utils.config_loader import ConfigLoader

logger = logging.getLogger(__name__)
router = APIRouter()

# Request/Response models
class TranscriptAnalysisRequest(BaseModel):
    transcript: str = Field(..., description="Meeting transcript text")
    meeting_id: Optional[str] = Field(None, description="Optional meeting identifier")
    analysis_type: str = Field("comprehensive", description="Type of analysis to perform")

class RealTimeStartRequest(BaseModel):
    meeting_id: str = Field(..., description="Unique meeting identifier")
    platform: str = Field("web", description="Platform identifier")

class TranscriptChunkRequest(BaseModel):
    speaker: str = Field(..., description="Speaker name")
    dialogue: str = Field(..., description="Spoken content")
    timestamp: Optional[datetime] = Field(None, description="Optional timestamp")

class AnalysisResponse(BaseModel):
    analysis_id: str
    meeting_id: str
    inclusivity_score: float
    summary: str
    key_insights: List[str]
    detailed_findings: Dict[str, Any]
    recommendations: List[str]
    analyzed_at: datetime

class RealTimeMetricsResponse(BaseModel):
    meeting_id: str
    inclusivity_score: float
    speaking_time_imbalance: float
    interruption_rate: float
    active_alerts: int
    unique_speakers: int

class AlertResponse(BaseModel):
    has_alert: bool
    alert: Optional[Dict[str, Any]] = None
    suggestion: Optional[str] = None

# In-memory storage for real-time meetings
active_meetings = {}

@router.post("/analyze/transcript", response_model=AnalysisResponse)
async def analyze_transcript(request: TranscriptAnalysisRequest):
    """Analyze a complete meeting transcript"""
    try:
        logger.info(f"Analyzing transcript for meeting: {request.meeting_id}")
        
        # Parse transcript
        transcript = MeetingTranscript(request.transcript)
        
        # Perform analysis
        analyzer = LLMInclusivityAnalyzer(transcript, ConfigLoader.load_config())
        analysis_results = await analyzer.analyze_comprehensive()
        
        # Generate response
        return AnalysisResponse(
            analysis_id=str(uuid.uuid4()),
            meeting_id=request.meeting_id or str(uuid.uuid4()),
            inclusivity_score=analysis_results.get('inclusivity_score', 0),
            summary=analysis_results.get('summary', 'Analysis completed'),
            key_insights=analysis_results.get('key_insights', []),
            detailed_findings=analysis_results.get('detailed_findings', {}),
            recommendations=analysis_results.get('recommendations', []),
            analyzed_at=datetime.utcnow()
        )
        
    except Exception as e:
        logger.error(f"Transcript analysis failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@router.post("/realtime/start")
async def start_real_time_monitoring(request: RealTimeStartRequest):
    """Start real-time monitoring for a meeting"""
    try:
        if request.meeting_id in active_meetings:
            raise HTTPException(status_code=400, detail="Meeting already being monitored")
            
        monitor = RealTimeMonitor(request.meeting_id, ConfigLoader.load_config())
        active_meetings[request.meeting_id] = monitor
        
        logger.info(f"Started real-time monitoring for meeting: {request.meeting_id}")
        
        return {
            "meeting_id": request.meeting_id,
            "status": "monitoring_started",
            "started_at": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Failed to start monitoring: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to start monitoring: {str(e)}")

@router.post("/realtime/{meeting_id}/chunk", response_model=AlertResponse)
async def add_transcript_chunk(
    meeting_id: str, 
    chunk: TranscriptChunkRequest,
    background_tasks: BackgroundTasks
):
    """Add a transcript chunk to real-time monitoring"""
    if meeting_id not in active_meetings:
        raise HTTPException(status_code=404, detail="Meeting not found or monitoring not started")
    
    try:
        monitor = active_meetings[meeting_id]
        alert_data = monitor.add_transcript_chunk(chunk.speaker, chunk.dialogue)
        
        logger.debug(f"Processed transcript chunk for meeting: {meeting_id}")
        
        return AlertResponse(**alert_data)
        
    except Exception as e:
        logger.error(f"Failed to process transcript chunk: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to process transcript chunk: {str(e)}")

@router.get("/realtime/{meeting_id}/metrics", response_model=RealTimeMetricsResponse)
async def get_real_time_metrics(meeting_id: str):
    """Get current metrics for a monitored meeting"""
    if meeting_id not in active_meetings:
        raise HTTPException(status_code=404, detail="Meeting not found or monitoring not started")
    
    try:
        monitor = active_meetings[meeting_id]
        metrics = monitor.get_real_time_metrics()
        
        return RealTimeMetricsResponse(
            meeting_id=meeting_id,
            inclusivity_score=metrics.get('inclusivity_score', 0),
            speaking_time_imbalance=metrics.get('speaking_time_imbalance', 0),
            interruption_rate=metrics.get('interruption_rate', 0),
            active_alerts=metrics.get('active_alerts', 0),
            unique_speakers=metrics.get('unique_speakers', 0)
        )
        
    except Exception as e:
        logger.error(f"Failed to get metrics: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get metrics: {str(e)}")

@router.post("/realtime/{meeting_id}/stop")
async def stop_real_time_monitoring(meeting_id: str):
    """Stop real-time monitoring and get final report"""
    if meeting_id not in active_meetings:
        raise HTTPException(status_code=404, detail="Meeting not found or monitoring not started")
    
    try:
        monitor = active_meetings[meeting_id]
        final_report = monitor.stop_monitoring()
        
        # Remove from active meetings
        del active_meetings[meeting_id]
        
        logger.info(f"Stopped real-time monitoring for meeting: {meeting_id}")
        
        return {
            "meeting_id": meeting_id,
            "status": "monitoring_stopped",
            "final_report": final_report,
            "stopped_at": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to stop monitoring: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to stop monitoring: {str(e)}")

@router.get("/meetings")
async def list_meetings():
    """List all active meetings"""
    return {
        "active_meetings": list(active_meetings.keys()),
        "count": len(active_meetings)
    }

@router.get("/config")
async def get_config():
    """Get current configuration (excluding sensitive data)"""
    config = ConfigLoader.load_config()
    # Remove sensitive information
    safe_config = {
        'app': config.get('app', {}),
        'analysis': config.get('analysis', {}),
        'api': config.get('api', {})
    }
    return safe_config