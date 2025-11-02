import requests
import time
import json
from datetime import datetime

class GoogleMeetIntegration:
    def __init__(self):
        self.base_url = "http://localhost:8000/api/v1"
        self.meeting_id = f"gm_live_{int(time.time())}"
        self.is_active = False
        
    def start_live_analysis(self):
        """Start live analysis of Google Meet"""
        print("🚀 Starting Google Meet Live Analysis")
        print("="*60)
        
        response = requests.post(f"{self.base_url}/realtime/start", json={
            "meeting_id": self.meeting_id,
            "platform": "google_meet_live"
        })
        
        if response.status_code == 200:
            self.is_active = True
            print("✅ Live analysis started!")
            print(f"📋 Meeting ID: {self.meeting_id}")
            print("\n🎯 Instructions:")
            print("1. Open Google Meet in your browser")
            print("2. Open browser console (F12 → Console)")
            print("3. Paste the helper script from browser_helper.js")
            print("4. Use addSpeakerTurn() to log conversation")
            print("5. This script will monitor for alerts in real-time")
            print("\nPress Ctrl+C to stop monitoring")
            return True
        else:
            print(f"❌ Failed to start: {response.text}")
            return False
    
    def add_turn_from_browser(self, speaker: str, dialogue: str):
        """Add a turn captured from browser"""
        if not self.is_active:
            return
        
        print(f"🎤 {speaker}: {dialogue}")
        
        response = requests.post(
            f"{self.base_url}/realtime/{self.meeting_id}/chunk",
            json={
                "speaker": speaker,
                "dialogue": dialogue,
                "timestamp": datetime.utcnow().isoformat()
            }
        )
        
        if response.status_code == 200:
            alert_data = response.json()
            if alert_data['has_alert']:
                print(f"🚨 ALERT: {alert_data['alert']['message']}")
                print(f"💡 Suggestion: {alert_data['suggestion']}")
                
                # You could send this alert to a notification system
                self._send_alert_notification(alert_data)
    
    def _send_alert_notification(self, alert_data):
        """Send alert notification (extend this for actual notifications)"""
        # This could be:
        # - Browser notification
        # - Sound alert
        # - Email/SMS
        # - Integration with chat apps
        
        print(f"🔔 ALERT NOTIFICATION: {alert_data['alert']['message']}")
    
    def monitor_metrics(self):
        """Continuously monitor and display metrics"""
        try:
            while self.is_active:
                metrics = self.get_metrics()
                if metrics:
                    # Show metrics every 2 minutes
                    if int(time.time()) % 120 == 0:
                        self.display_metrics(metrics)
                
                time.sleep(10)  # Check every 10 seconds
                
        except KeyboardInterrupt:
            self.stop_analysis()
    
    def get_metrics(self):
        """Get current metrics"""
        response = requests.get(f"{self.base_url}/realtime/{self.meeting_id}/metrics")
        if response.status_code == 200:
            return response.json()
        return None
    
    def display_metrics(self, metrics):
        """Display metrics"""
        print(f"\n📊 Live Metrics - Score: {metrics['inclusivity_score']}/10 | "
              f"Speakers: {metrics['unique_speakers']} | "
              f"Alerts: {metrics['active_alerts']}")
    
    def stop_analysis(self):
        """Stop the analysis"""
        if not self.is_active:
            return
        
        print("\n🛑 Stopping Google Meet analysis...")
        response = requests.post(f"{self.base_url}/realtime/{self.meeting_id}/stop")
        
        if response.status_code == 200:
            result = response.json()
            report = result['final_report']
            
            print("\n📈 FINAL ANALYSIS REPORT")
            print("="*50)
            print(f"🎯 Final Inclusivity Score: {report['final_metrics']['inclusivity_score']}/10")
            print(f"⏱️  Meeting Duration: {report['duration_minutes']:.1f} minutes")
            print(f"💬 Total Conversation Turns: {report['total_transcript_chunks']}")
            print(f"👥 Unique Speakers: {len(report['speaker_statistics'])}")
            print(f"🚨 Total Alerts: {report['total_alerts']}")
            
            # Save detailed report
            filename = f"google_meet_final_{self.meeting_id}.json"
            with open(filename, 'w') as f:
                json.dump(report, f, indent=2)
            print(f"💾 Full report saved to: {filename}")
            
            self.is_active = False

# Manual input version for testing
def manual_google_meet_test():
    """Manual testing with simulated Google Meet"""
    integration = GoogleMeetIntegration()
    
    if integration.start_live_analysis():
        print("\n🎭 Simulated Google Meet Conversation")
        print("Add conversation turns manually:")
        
        # Sample conversation for testing
        test_conversation = [
            ("Alice", "Hey team, thanks for joining the Google Meet!"),
            ("Bob", "Happy to be here. Let's discuss the project updates."),
            ("Carol", "I have some concerns about the timeline."),
            ("Alice", "Go ahead Carol, what are your concerns?"),
            ("Bob", "(interrupting) Actually, before we get into that, I want to talk about budget."),
            ("Alice", "Let's hear Carol's concerns first, then we'll discuss budget."),
            ("Carol", "Thanks Alice. I'm worried we're underestimating the testing phase."),
            ("David", "I agree with Carol. We need at least two more weeks for proper testing."),
            ("Alice", "That's a valid point. Let's adjust the timeline accordingly."),
        ]
        
        for speaker, dialogue in test_conversation:
            integration.add_turn_from_browser(speaker, dialogue)
            time.sleep(3)  # Simulate real conversation timing
        
        integration.stop_analysis()

if __name__ == "__main__":
    print("Choose testing method:")
    print("1. Interactive manual input")
    print("2. Simulated Google Meet")
    print("3. Browser console helper")
    
    choice = input("Enter choice (1, 2, or 3): ").strip()
    
    if choice == "1":
        from google_meet_monitor import InteractiveGoogleMeetAnalyzer
        analyzer = InteractiveGoogleMeetAnalyzer()
        analyzer.start_interactive_session()
    elif choice == "2":
        manual_google_meet_test()
    elif choice == "3":
        integration = GoogleMeetIntegration()
        integration.start_live_analysis()
        print("\n🔧 Now use the browser helper script to capture conversation!")
        integration.monitor_metrics()
    else:
        print("Invalid choice")