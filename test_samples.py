import requests
import json
import time

BASE_URL = "http://localhost:8000/api/v1"

def test_sample_meetings():
    """Test different meeting scenarios"""
    
    samples = {
        "balanced_meeting": """
        Alice: Let's start the project discussion. I think we should focus on the user interface first.
        Bob: I agree with Alice. The UI is crucial for user adoption.
        Carol: From a technical perspective, we should also consider the backend architecture.
        David: Carol makes a good point. Let me share some thoughts on the database design.
        Alice: Thanks David. Bob, what are your thoughts on the timeline?
        Bob: I believe we can complete the UI in two weeks if we start immediately.
        Carol: That seems reasonable. David, does that work with the backend schedule?
        David: Yes, we can work in parallel. I'll have the API ready by then.
        """,
        
        "dominated_meeting": """
        Alice: I think we should use React for the frontend and Node.js for the backend.
        Bob: That sounds good but-
        Alice: And we'll use MongoDB for the database because it's flexible.
        Carol: I was thinking maybe-
        Alice: Also we need to deploy on AWS. I've used it before and it's reliable.
        Bob: Actually, I have experience with-
        Alice: So the plan is set. React, Node.js, MongoDB, AWS. Any questions?
        Carol: Well, I-
        Alice: Great! Meeting adjourned.
        """,
        
        "interruption_meeting": """
        Alice: Let's discuss the Q1 results. We achieved-
        Bob: (interrupting) The sales numbers were fantastic!
        Alice: As I was saying, we achieved 15% growth but-
        Carol: (cutting in) Marketing really delivered this quarter!
        Alice: Could you please let me finish? We have some concerns about Q2 projections.
        Bob: Sorry, go ahead Alice.
        Alice: Thank you. As I was saying, we need to address the declining engagement metrics.
        """
    }
    
    for meeting_type, transcript in samples.items():
        print(f"\n📊 Testing {meeting_type.replace('_', ' ').title()}...")
        
        payload = {
            "transcript": transcript,
            "meeting_id": f"test_{meeting_type}",
            "analysis_type": "comprehensive"
        }
        
        try:
            response = requests.post(f"{BASE_URL}/analyze/transcript", json=payload)
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Score: {result['inclusivity_score']}/10")
                print(f"📝 Summary: {result['summary'][:100]}...")
                
                # Show key insights
                for i, insight in enumerate(result['key_insights'][:2], 1):
                    print(f"   {i}. {insight}")
            else:
                print(f"❌ Failed: {response.status_code} - {response.text}")
                
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_sample_meetings()