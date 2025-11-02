from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import time
import json
from datetime import datetime

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

class GoogleMeetRealtimeAnalyzer:
    def __init__(self):
        self.base_url = "http://localhost:8000/api/v1"
        self.meeting_id = f"gm_realtime_{int(time.time())}"
        self.is_active = False
        
    def start_analysis(self):
        """Start the real-time analysis"""
        response = requests.post(f"{self.base_url}/realtime/start", json={
            "meeting_id": self.meeting_id,
            "platform": "google_meet"
        })
        
        if response.status_code == 200:
            self.is_active = True
            print(f"✅ Real-time analysis started! Meeting ID: {self.meeting_id}")
            return True
        else:
            print(f"❌ Failed to start analysis: {response.text}")
            return False
    
    def add_transcript_turn(self, speaker: str, dialogue: str):
        """Add a transcript turn"""
        if not self.is_active:
            return
        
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
                return alert_data
        else:
            print(f"❌ Error adding turn: {response.text}")
        
        return None
    
    def stop_analysis(self):
        """Stop the analysis and generate report"""
        if not self.is_active:
            return
        
        response = requests.post(f"{self.base_url}/realtime/{self.meeting_id}/stop")
        if response.status_code == 200:
            result = response.json()
            report = result['final_report']
            print("\n📈 FINAL REPORT")
            print("="*50)
            print(f"🎯 Final Score: {report['final_metrics']['inclusivity_score']}/10")
            print(f"⏱️  Duration: {report['duration_minutes']} minutes")
            print(f"💬 Total Turns: {report['total_transcript_chunks']}")
            print(f"🚨 Total Alerts: {report['total_alerts']}")
            
            filename = f"google_meet_realtime_{self.meeting_id}.json"
            with open(filename, 'w') as f:
                json.dump(report, f, indent=2)
            print(f"💾 Full report saved to: {filename}")
            
            self.is_active = False
            return report
        else:
            print(f"❌ Error stopping analysis: {response.text}")
            return None

# Global analyzer instance
analyzer = GoogleMeetRealtimeAnalyzer()

@app.route('/start', methods=['POST'])
def start_analysis():
    if analyzer.start_analysis():
        return jsonify({"status": "started", "meeting_id": analyzer.meeting_id})
    else:
        return jsonify({"error": "Failed to start analysis"}), 500

@app.route('/add_turn', methods=['POST'])
def add_turn():
    data = request.json
    speaker = data.get('speaker')
    dialogue = data.get('dialogue')
    
    if not speaker or not dialogue:
        return jsonify({"error": "Speaker and dialogue are required"}), 400
    
    alert = analyzer.add_transcript_turn(speaker, dialogue)
    return jsonify({"status": "added", "alert": alert})

@app.route('/stop', methods=['POST'])
def stop_analysis():
    report = analyzer.stop_analysis()
    if report:
        return jsonify({"status": "stopped", "report": report})
    else:
        return jsonify({"error": "Failed to stop analysis"}), 500

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy"})

if __name__ == '__main__':
    print("🚀 Starting Google Meet Realtime Analyzer Server...")
    print("📡 This server will receive transcript turns from the browser helper")
    app.run(port=5000, debug=False)