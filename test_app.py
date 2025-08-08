import pytest
import asyncio
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_read_main():
    """Test the main page loads correctly"""
    response = client.get("/")
    assert response.status_code == 200
    assert "AI-Powered API Generator" in response.text

def test_upload_repository_endpoint():
    """Test the upload repository endpoint exists"""
    response = client.post("/upload-repository")
    # Should return 422 (validation error) because no file is provided
    assert response.status_code == 422

def test_process_git_endpoint():
    """Test the process git endpoint exists"""
    response = client.post("/process-git")
    # Should return 422 (validation error) because no data is provided
    assert response.status_code == 422

def test_api_endpoint():
    """Test the API endpoint exists"""
    response = client.get("/api/test-id")
    # Should return 404 because test-id doesn't exist
    assert response.status_code == 404

def test_docs_endpoint():
    """Test the docs endpoint exists"""
    response = client.get("/docs/test-id")
    # Should return 404 because test-id doesn't exist
    assert response.status_code == 404

if __name__ == "__main__":
    pytest.main([__file__])
