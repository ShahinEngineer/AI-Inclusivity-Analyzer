import requests
import time
import random
from datetime import datetime

class RealTimeMeetingTester:
    def __init__(self):
        self.base_url = "http://localhost:8000/api/v1"
        self.meeting_id = f"realtime_test_{int(time.time())}"
        
    def start_meeting(self):
        """Start real-time monitoring"""
        print("🎬 Starting real-time meeting...")
        response = requests.post(f"{self.base_url}/realtime/start", json={
            "meeting_id": self.meeting_id,
            "platform": "test"
        })
        
        if response.status_code == 200:
            print("✅ Meeting monitoring started")
            return True
        else:
            print(f"❌ Failed to start: {response.text}")
            return False
    
    def simulate_conversation(self):
        """Simulate a real meeting conversation"""
        speakers = ["Alice", "Bob", "Carol", "David"]
        scenarios = [
            # Balanced conversation
            {"speaker": "Alice", "text": "Let's start with the project updates. Bob, can you share your progress?"},
            {"speaker": "Bob", "text": "Sure, we've completed 80% of the backend API development."},
            {"speaker": "Carol", "text": "That's great! On the frontend, we're at about 70% completion."},
            {"speaker": "David", "text": "I've been working on the database design and it's coming along well."},
            
            # Some interruptions
            {"speaker": "Alice", "text": "So overall we're on track for the-"},
            {"speaker": "Bob", "text": "(interrupting) Actually, let me mention one issue we're facing..."},
            {"speaker": "Alice", "text": "Please let me finish first, Bob."},
            
            # More balanced discussion
            {"speaker": "Carol", "text": "What are the main challenges you're facing, Bob?"},
            {"speaker": "David", "text": "Yes, maybe we can help brainstorm solutions."},
            {"speaker": "Bob", "text": "We're having performance issues with the authentication service."},
            
            # Long monologue
            {"speaker": "Alice", "text": "I think we need to consider scaling our infrastructure. " + 
             "We should look at containerization and maybe Kubernetes. " +
             "Also, we need to think about monitoring and logging. " +
             "And don't forget about security considerations. " +
             "We should implement proper authentication and authorization. " +
             "Plus, we need to consider data backup strategies."},
            
            # Wrap up
            {"speaker": "Carol", "text": "Those are all good points. Let's create action items."},
            {"speaker": "David", "text": "I'll research containerization options."},
            {"speaker": "Bob", "text": "I'll optimize the authentication service."},
        ]
        
        print("\n💬 Simulating meeting conversation...")
        for i, turn in enumerate(scenarios, 1):
            print(f"\n--- Turn {i}: {turn['speaker']} ---")
            print(f"   {turn['text']}")
            
            # Send to API
            response = requests.post(
                f"{self.base_url}/realtime/{self.meeting_id}/chunk",
                json={
                    "speaker": turn["speaker"],
                    "dialogue": turn["text"],
                    "timestamp": datetime.utcnow().isoformat()
                }
            )
            
            if response.status_code == 200:
                alert_data = response.json()
                if alert_data['has_alert']:
                    print(f"   🚨 ALERT: {alert_data['alert']['message']}")
                    print(f"   💡 Suggestion: {alert_data['suggestion']}")
            else:
                print(f"   ❌ Error: {response.status_code}")
            
            # Wait between turns
            time.sleep(2)
    
    def check_metrics(self):
        """Check current meeting metrics"""
        print("\n📊 Checking current metrics...")
        response = requests.get(f"{self.base_url}/realtime/{self.meeting_id}/metrics")
        
        if response.status_code == 200:
            metrics = response.json()
            print(f"   🎯 Inclusivity Score: {metrics['inclusivity_score']}/10")
            print(f"   ⚖️  Speaking Imbalance: {metrics['speaking_time_imbalance']}%")
            print(f"   🚨 Interruption Rate: {metrics['interruption_rate']}%")
            print(f"   👥 Unique Speakers: {metrics['unique_speakers']}")
            print(f"   ⚠️  Active Alerts: {metrics['active_alerts']}")
        else:
            print(f"   ❌ Failed to get metrics: {response.text}")
    
    def stop_meeting(self):
        """Stop meeting and get final report"""
        print("\n🛑 Stopping meeting...")
        response = requests.post(f"{self.base_url}/realtime/{self.meeting_id}/stop")
        
        if response.status_code == 200:
            result = response.json()
            report = result['final_report']
            print("✅ Meeting stopped")
            print(f"📈 Final Score: {report['final_metrics']['inclusivity_score']}/10")
            print(f"💬 Total Turns: {report['total_transcript_chunks']}")
            print(f"🚨 Total Alerts: {report['total_alerts']}")
            
            # Show alert breakdown
            if report['alerts_by_type']:
                print("📋 Alerts by type:")
                for alert_type, count in report['alerts_by_type'].items():
                    print(f"   - {alert_type}: {count}")
        else:
            print(f"❌ Failed to stop: {response.text}")
    
    def run_full_test(self):
        """Run complete real-time test"""
        print("🚀 Starting Real-Time Meeting Analysis Test")
        print("=" * 50)
        
        if not self.start_meeting():
            return
        
        # Simulate first half of meeting
        first_half = 8
        print(f"\n🎯 First half of meeting ({first_half} turns)")
        self.simulate_conversation_part(first_half)
        self.check_metrics()
        
        # Simulate second half
        print(f"\n🎯 Second half of meeting")
        self.simulate_conversation_part(7)
        self.check_metrics()
        
        self.stop_meeting()
    
    def simulate_conversation_part(self, num_turns):
        """Simulate part of a conversation"""
        speakers = ["Alice", "Bob", "Carol", "David"]
        topics = [
            "user interface design", "backend architecture", "project timeline", 
            "testing strategy", "deployment plan", "team resources"
        ]
        
        for i in range(num_turns):
            speaker = random.choice(speakers)
            topic = random.choice(topics)
            
            # Vary dialogue length and style
            if i % 4 == 0:  # Occasionally add interruptions
                dialogue = f"(interrupting) Actually, let me jump in about {topic}."
            elif i % 5 == 0:  # Occasionally long monologue
                dialogue = f"I have extensive thoughts on {topic}. " + "This is important because " * 3 + "we need to consider all aspects."
            else:
                dialogue = f"I think we should consider {topic} from different perspectives."
            
            print(f"\n--- Turn: {speaker} ---")
            print(f"   {dialogue}")
            
            response = requests.post(
                f"{self.base_url}/realtime/{self.meeting_id}/chunk",
                json={"speaker": speaker, "dialogue": dialogue}
            )
            
            if response.status_code == 200:
                alert_data = response.json()
                if alert_data['has_alert']:
                    print(f"   🚨 ALERT: {alert_data['alert']['message']}")
            
            time.sleep(1)

if __name__ == "__main__":
    tester = RealTimeMeetingTester()
    tester.run_full_test()