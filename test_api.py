"""
Unit tests for Flask API
Run with: pytest test_api.py
"""
import pytest
from app import app, db, Job, ScraperLog
from datetime import datetime

@pytest.fixture
def client():
    """Create test client"""
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'

    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            # Add sample data
            job = Job(
                title='Test Developer',
                company='Test Company',
                location='Remote',
                url='https://test.com/job1',
                source='test',
                technologies='python,flask',
                remote=True
            )
            db.session.add(job)
            db.session.commit()
        yield client

def test_api_info(client):
    """Test API info endpoint"""
    response = client.get('/api')
    assert response.status_code == 200
    data = response.get_json()
    assert data['name'] == 'Job Scraper API'
    assert 'endpoints' in data

def test_get_jobs(client):
    """Test getting all jobs"""
    response = client.get('/api/jobs')
    assert response.status_code == 200
    data = response.get_json()
    assert 'jobs' in data
    assert 'total' in data
    assert len(data['jobs']) > 0

def test_get_job_by_id(client):
    """Test getting specific job"""
    response = client.get('/api/jobs/1')
    assert response.status_code == 200
    data = response.get_json()
    assert data['title'] == 'Test Developer'
    assert data['company'] == 'Test Company'

def test_search_jobs(client):
    """Test job search"""
    response = client.get('/api/jobs/search?q=python')
    assert response.status_code == 200
    data = response.get_json()
    assert 'jobs' in data
    assert data['query'] == 'python'

def test_get_stats(client):
    """Test statistics endpoint"""
    response = client.get('/api/stats')
    assert response.status_code == 200
    data = response.get_json()
    assert 'total_jobs' in data
    assert 'total_companies' in data
    assert data['total_jobs'] >= 1

def test_404_error(client):
    """Test 404 error handling"""
    response = client.get('/api/jobs/9999')
    assert response.status_code == 404

def test_search_without_query(client):
    """Test search without query parameter"""
    response = client.get('/api/jobs/search')
    assert response.status_code == 400
    data = response.get_json()
    assert 'error' in data
