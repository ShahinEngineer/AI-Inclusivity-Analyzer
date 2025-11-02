"""
API endpoint tests
"""

import pytest
from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)

def test_health_check():
    """Test health check endpoint"""
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data

def test_analyze_transcript():
    """Test transcript analysis endpoint"""
    test_transcript = """
    Alex: Let's start the meeting.
    Sam: I have updates on the project.
    Taylor: I'd like to add something.
    Alex: Let Sam finish first.
    """
    
    response = client.post("/api/v1/analyze/transcript", json={
        "transcript": test_transcript,
        "meeting_id": "test_meeting_001",
        "analysis_type": "comprehensive"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert "analysis_id" in data
    assert "inclusivity_score" in data
    assert "key_insights" in data

def test_invalid_transcript():
    """Test analysis with invalid transcript"""
    response = client.post("/api/v1/analyze/transcript", json={
        "transcript": "",
        "meeting_id": "test_meeting_002"
    })
    
    assert response.status_code == 200

def test_config_endpoint():
    """Test config endpoint"""
    response = client.get("/api/v1/config")
    assert response.status_code == 200
    data = response.json()
    assert "app" in data
    assert "api" in data