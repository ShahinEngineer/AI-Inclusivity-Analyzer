"""
Real-time meeting monitoring and alert system
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from collections import defaultdict, deque

logger = logging.getLogger(__name__)

class RealTimeMonitor:
    """Monitors meeting in real-time for inclusivity issues"""
    
    def __init__(self, meeting_id: str, config: Dict[str, Any]):
        self.meeting_id = meeting_id
        self.config = config
        self.transcript_history = []
        self.speaker_stats = defaultdict(lambda: {'turns': 0, 'words': 0, 'interruptions': 0})
        self.alerts = []
        self.metrics_history = deque(maxlen=50)  # Keep last 50 metrics
        self.start_time = datetime.utcnow()
        self.is_monitoring = True
        
        logger.info(f"Started real-time monitoring for meeting: {meeting_id}")
    
    def add_transcript_chunk(self, speaker: str, dialogue: str) -> Dict[str, Any]:
        """Add a transcript chunk and check for alerts"""
        if not self.is_monitoring:
            return {'has_alert': False}
        
        try:
            # Update speaker statistics
            self.speaker_stats[speaker]['turns'] += 1
            self.speaker_stats[speaker]['words'] += len(dialogue.split())
            
            # Store transcript chunk
            chunk_data = {
                'speaker': speaker,
                'dialogue': dialogue,
                'timestamp': datetime.utcnow(),
                'turn_number': len(self.transcript_history) + 1
            }
            self.transcript_history.append(chunk_data)
            
            # Check for alerts
            alert = self._check_for_alerts(speaker, dialogue)
            
            # Update metrics history
            self._update_metrics_history()
            
            return alert
            
        except Exception as e:
            logger.error(f"Error processing transcript chunk: {e}")
            return {'has_alert': False}
    
    def _check_for_alerts(self, speaker: str, dialogue: str) -> Dict[str, Any]:
        """Check if current chunk should trigger an alert"""
        alerts = []
        
        # Check for rapid consecutive turns (dominating)
        recent_turns = self.transcript_history[-5:]  # Last 5 turns
        speaker_turns = sum(1 for turn in recent_turns if turn['speaker'] == speaker)
        
        if speaker_turns >= 4:
            alerts.append({
                'type': 'domination',
                'message': f'{speaker} is speaking frequently in recent turns',
                'severity': 'medium',
                'suggestion': 'Consider inviting others to contribute'
            })
        
        # Check for long monologues
        word_count = len(dialogue.split())
        if word_count > 100:  # Very long turn
            alerts.append({
                'type': 'monologue',
                'message': f'{speaker} is speaking at length',
                'severity': 'low',
                'suggestion': 'Consider breaking into smaller discussion points'
            })
        
        # Check for interruption patterns (simplified)
        if any(word in dialogue.lower() for word in ['interrupting', 'cutting in', 'but wait']):
            self.speaker_stats[speaker]['interruptions'] += 1
            if self.speaker_stats[speaker]['interruptions'] >= 2:
                alerts.append({
                    'type': 'interruption',
                    'message': f'{speaker} has multiple interruptions',
                    'severity': 'medium',
                    'suggestion': 'Practice active listening and allow others to finish'
                })
        
        if alerts:
            # Return the highest severity alert
            highest_alert = max(alerts, key=lambda x: self._severity_to_number(x['severity']))
            self.alerts.append(highest_alert)
            
            return {
                'has_alert': True,
                'alert': highest_alert,
                'suggestion': highest_alert.get('suggestion')
            }
        
        return {'has_alert': False}
    
    def _severity_to_number(self, severity: str) -> int:
        """Convert severity string to numeric value for comparison"""
        severity_map = {'low': 1, 'medium': 2, 'high': 3}
        return severity_map.get(severity, 0)
    
    def _update_metrics_history(self):
        """Update metrics history with current state"""
        metrics = self.get_real_time_metrics()
        self.metrics_history.append({
            'timestamp': datetime.utcnow(),
            'metrics': metrics
        })
    
    def get_real_time_metrics(self) -> Dict[str, Any]:
        """Get current real-time metrics"""
        if not self.transcript_history:
            return {
                'inclusivity_score': 5.0,
                'speaking_time_imbalance': 0.0,
                'interruption_rate': 0.0,
                'active_alerts': 0,
                'unique_speakers': 0
            }
        
        # Calculate basic metrics
        total_turns = len(self.transcript_history)
        unique_speakers = len(self.speaker_stats)
        
        # Calculate speaking time imbalance
        turn_counts = [stats['turns'] for stats in self.speaker_stats.values()]
        if turn_counts:
            max_turns = max(turn_counts)
            total_turns_sum = sum(turn_counts)
            imbalance = (max_turns / total_turns_sum) if total_turns_sum > 0 else 0
        else:
            imbalance = 0
        
        # Calculate interruption rate
        total_interruptions = sum(stats['interruptions'] for stats in self.speaker_stats.values())
        interruption_rate = (total_interruptions / total_turns) * 100 if total_turns > 0 else 0
        
        # Calculate inclusivity score (simplified)
        base_score = 7.0
        if imbalance > 0.6:  # Very imbalanced
            base_score -= 2.0
        if interruption_rate > 20:  # High interruption rate
            base_score -= 1.5
        if unique_speakers >= 4:  # Good diversity
            base_score += 0.5
        
        score = max(1.0, min(10.0, base_score))
        
        return {
            'inclusivity_score': round(score, 1),
            'speaking_time_imbalance': round(imbalance * 100, 1),
            'interruption_rate': round(interruption_rate, 1),
            'active_alerts': len([a for a in self.alerts if a.get('severity') in ['medium', 'high']]),
            'unique_speakers': unique_speakers,
            'total_turns': total_turns,
            'meeting_duration': (datetime.utcnow() - self.start_time).total_seconds() / 60
        }
    
    def stop_monitoring(self) -> Dict[str, Any]:
        """Stop monitoring and return final report"""
        self.is_monitoring = False
        final_metrics = self.get_real_time_metrics()
        
        final_report = {
            'meeting_id': self.meeting_id,
            'start_time': self.start_time.isoformat(),
            'end_time': datetime.utcnow().isoformat(),
            'duration_minutes': round((datetime.utcnow() - self.start_time).total_seconds() / 60, 1),
            'final_metrics': final_metrics,
            'total_alerts': len(self.alerts),
            'alerts_by_type': self._categorize_alerts(),
            'speaker_statistics': dict(self.speaker_stats),
            'total_transcript_chunks': len(self.transcript_history)
        }
        
        logger.info(f"Stopped monitoring for meeting: {self.meeting_id}")
        return final_report
    
    def _categorize_alerts(self) -> Dict[str, int]:
        """Categorize alerts by type and severity"""
        categories = defaultdict(int)
        for alert in self.alerts:
            alert_type = alert.get('type', 'unknown')
            categories[alert_type] += 1
        return dict(categories)