import requests
import time
import json
from datetime import datetime
import threading
from flask import Flask, request, jsonify
from flask_cors import CORS

class GoogleMeetLiveAnalyzer:
    def __init__(self):
        self.base_url = "http://localhost:8000/api/v1"
        self.meeting_id = f"google_meet_live_{int(time.time())}"
        self.is_active = False
        self.app = Flask(__name__)
        CORS(self.app)
        self.setup_flask_routes()
        
    def setup_flask_routes(self):
        """Setup Flask routes to receive transcript turns"""
        
        @self.app.route('/health', methods=['GET'])
        def health():
            return jsonify({"status": "healthy", "meeting_id": self.meeting_id})
        
        @self.app.route('/add_turn', methods=['POST'])
        def add_turn():
            data = request.json
            speaker = data.get('speaker', 'Unknown')
            dialogue = data.get('dialogue', '')
            
            print(f"🎤 {speaker}: {dialogue}")
            
            # Send to main API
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
                    return jsonify({"alert": alert_data['alert']})
            
            return jsonify({"status": "added"})
        
        @self.app.route('/metrics', methods=['GET'])
        def get_metrics():
            response = requests.get(f"{self.base_url}/realtime/{self.meeting_id}/metrics")
            if response.status_code == 200:
                return jsonify(response.json())
            return jsonify({"error": "Failed to get metrics"}), 500

    def start_analysis(self):
        """Start the real-time analysis"""
        print("🚀 Starting Google Meet Live Analysis")
        print("="*60)
        
        # Start real-time monitoring
        response = requests.post(f"{self.base_url}/realtime/start", json={
            "meeting_id": self.meeting_id,
            "platform": "google_meet"
        })
        
        if response.status_code == 200:
            self.is_active = True
            print("✅ Real-time analysis started!")
            print(f"📋 Meeting ID: {self.meeting_id}")
            
            # Start Flask server in a thread
            flask_thread = threading.Thread(target=self.run_flask_server)
            flask_thread.daemon = True
            flask_thread.start()
            
            print(f"🌐 Forwarding server running on: http://localhost:5001")
            print("\n🎯 Browser Setup Instructions:")
            print("1. Open Google Meet in your browser")
            print("2. Open browser console (F12 → Console)")
            print("3. Paste the fixed browser helper script")
            print("4. Run this command:")
            print(f"   setupAnalysisServer('http://localhost:5001/add_turn')")
            print("\n5. Now use: addSpeakerTurn('Speaker Name', 'Dialogue')")
            print("6. Turns will be automatically analyzed in real-time!")
            
            return True
        else:
            print(f"❌ Failed to start: {response.text}")
            return False
    
    def run_flask_server(self):
        """Run the Flask server"""
        self.app.run(host='0.0.0.0', port=5001, debug=False, use_reloader=False)
    
    def monitor_metrics(self):
        """Monitor and display metrics periodically"""
        try:
            while self.is_active:
                metrics = self.get_metrics()
                if metrics:
                    # Show summary every 10 turns or 2 minutes
                    if metrics.get('total_turns', 0) % 10 == 0 or int(time.time()) % 120 == 0:
                        self.display_metrics_summary(metrics)
                
                time.sleep(15)  # Check every 15 seconds
                
        except KeyboardInterrupt:
            self.stop_analysis()
    
    def get_metrics(self):
        """Get current metrics"""
        try:
            response = requests.get(f"{self.base_url}/realtime/{self.meeting_id}/metrics")
            if response.status_code == 200:
                return response.json()
        except:
            pass
        return None
    
    def display_metrics_summary(self, metrics):
        """Display metrics summary"""
        print(f"\n📊 Live Metrics | Score: {metrics.get('inclusivity_score', 0)}/10 | "
              f"Turns: {metrics.get('total_turns', 0)} | "
              f"Speakers: {metrics.get('unique_speakers', 0)} | "
              f"Alerts: {metrics.get('active_alerts', 0)}")
    
    def stop_analysis(self):
        """Stop the analysis and generate report"""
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
            print(f"👥 Unique Speakers: {len(report.get('speaker_statistics', {}))}")
            print(f"🚨 Total Alerts: {report['total_alerts']}")
            
            if report.get('alerts_by_type'):
                print("\n📋 Alerts Breakdown:")
                for alert_type, count in report['alerts_by_type'].items():
                    print(f"   - {alert_type}: {count}")
            
            # Save detailed report
            filename = f"google_meet_final_{self.meeting_id}.json"
            with open(filename, 'w') as f:
                json.dump(report, f, indent=2)
            print(f"💾 Full report saved to: {filename}")
            
            self.is_active = False
        else:
            print(f"❌ Error stopping analysis: {response.text}")

def main():
    analyzer = GoogleMeetLiveAnalyzer()
    
    if analyzer.start_analysis():
        try:
            analyzer.monitor_metrics()
        except KeyboardInterrupt:
            print("\n\n🛑 Received interrupt signal...")
            analyzer.stop_analysis()

if __name__ == "__main__":
    main()