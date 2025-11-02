import requests
import json

def test_deepseek_connection():
    print("🔗 Testing DeepSeek Connection...")
    
    test_transcript = "Alex: Hello team. Sam: Hi everyone. Taylor: Good morning."
    
    payload = {
        "transcript": test_transcript,
        "meeting_id": "connection_test",
        "analysis_type": "comprehensive"
    }
    
    try:
        response = requests.post("http://localhost:8000/api/v1/analyze/transcript", json=payload)
        
        if response.status_code == 200:
            result = response.json()
            if "API key" in result.get('summary', '') or "Analysis failed" in result.get('summary', ''):
                print("❌ DeepSeek API connection failed - check API key")
                print(f"Response: {result}")
            else:
                print("✅ DeepSeek API connection successful!")
                print(f"Score: {result['inclusivity_score']}/10")
        else:
            print(f"❌ API request failed: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Connection test error: {e}")

if __name__ == "__main__":
    test_deepseek_connection()