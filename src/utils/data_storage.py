"""
Data storage and management utilities
"""

import os
import json
import logging
from typing import Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class DataStorage:
    """Manages data storage for analyses and transcripts"""
    
    def __init__(self, base_dir: str = "./data"):
        self.base_dir = base_dir
        self.ensure_directories()
    
    def ensure_directories(self):
        """Ensure all required directories exist"""
        directories = [
            self.base_dir,
            os.path.join(self.base_dir, 'analyses'),
            os.path.join(self.base_dir, 'exports'),
            os.path.join(self.base_dir, 'transcripts')
        ]
        
        for directory in directories:
            os.makedirs(directory, exist_ok=True)
    
    def save_analysis(self, analysis_data: Dict[str, Any], analysis_id: str) -> str:
        """Save analysis results to file"""
        try:
            filename = f"analysis_{analysis_id}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.json"
            filepath = os.path.join(self.base_dir, 'analyses', filename)
            
            # Add metadata
            analysis_data['metadata'] = {
                'analysis_id': analysis_id,
                'saved_at': datetime.utcnow().isoformat(),
                'version': '2.0.0'
            }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(analysis_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Analysis saved: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Failed to save analysis: {e}")
            raise
    
    def load_analysis(self, filepath: str) -> Optional[Dict[str, Any]]:
        """Load analysis results from file"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load analysis: {e}")
            return None
    
    def save_transcript(self, transcript_text: str, meeting_id: str) -> str:
        """Save transcript to file"""
        try:
            filename = f"transcript_{meeting_id}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.txt"
            filepath = os.path.join(self.base_dir, 'transcripts', filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(transcript_text)
            
            logger.info(f"Transcript saved: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Failed to save transcript: {e}")
            raise
    
    def export_report(self, report_data: str, format_type: str = 'txt', meeting_id: str = None) -> str:
        """Export report in specified format"""
        try:
            if not meeting_id:
                meeting_id = f"meeting_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"
            
            filename = f"report_{meeting_id}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.{format_type}"
            filepath = os.path.join(self.base_dir, 'exports', filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(report_data)
            
            logger.info(f"Report exported: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Failed to export report: {e}")
            raise
    
    def list_analyses(self, limit: int = 50) -> list:
        """List recent analyses"""
        analyses_dir = os.path.join(self.base_dir, 'analyses')
        if not os.path.exists(analyses_dir):
            return []
        
        files = []
        for filename in os.listdir(analyses_dir):
            if filename.endswith('.json'):
                filepath = os.path.join(analyses_dir, filename)
                stat = os.stat(filepath)
                files.append({
                    'filename': filename,
                    'filepath': filepath,
                    'created_at': datetime.fromtimestamp(stat.st_ctime),
                    'size': stat.st_size
                })
        
        # Sort by creation time, newest first
        files.sort(key=lambda x: x['created_at'], reverse=True)
        return files[:limit]