import pytest
from app import app as flask_app

@pytest.fixture
def app():
    yield flask_app

@pytest.fixture
def client(app):
    return app.test_client()

def test_index_get(client):
    """Test the index page (GET request)."""
    res = client.get('/')
    assert res.status_code == 200
    assert b"Upload Pan Card Image" in res.data

def test_index_post_no_file(client):
    """Test the index page (POST request) with no file."""
    res = client.post('/')
    assert res.status_code == 302
    assert b'Redirecting' in res.data

def test_index_post_invalid_file(client):
    """Test the index page (POST request) with an invalid file."""
    data = {
        'file_upload': (b'my file contents', 'test.txt')
    }
    res = client.post('/', data=data, content_type='multipart/form-data')
    assert res.status_code == 302
    assert b'Redirecting' in res.data
