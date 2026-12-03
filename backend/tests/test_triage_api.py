import pytest
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture
def client():
    with TestClient(app) as client:
        yield client


@pytest.mark.parametrize('marker', ['[timeout]', '[error]', '[bad-json]', '[bad-topic]', '[empty-draft]'])
def test_model_failure(client, marker):
    response = client.post('/api/triage', json={'text': marker})
    assert response.status_code == 200
    assert response.json() == {'status': 'manual_review', 'topic': None, 'draft': None}


@pytest.mark.parametrize('payload', [{}, {'text': ''}, {'text': '   '}, {'text': 123}, {'text': None}, {'text': []}, {'text': {}}, [], None])
def test_invalid_input(client, payload):
    response = client.post('/api/triage', json=payload)
    assert response.status_code == 400
    assert response.json() == {'status': 'invalid_input'}


def test_invalid_json(client):
    response = client.post('/api/triage', content='{"text":', headers={'Content-Type': 'application/json'})
    assert response.status_code == 400
    assert response.json() == {'status': 'invalid_input'}


@pytest.mark.parametrize('text,topic', [('Когда доставка?', 'delivery'), ('Какая цена?', 'pricing'), ('Здравствуйте', 'other')])
def test_success(client, text, topic):
    response = client.post('/api/triage', json={'text': text})
    assert response.status_code == 200
    data = response.json()
    assert data['status'] == 'ready'
    assert data['topic'] == topic
    assert isinstance(data['draft'], str) and data['draft'].strip()

