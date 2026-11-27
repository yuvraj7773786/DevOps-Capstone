import os, tempfile
from app.app import app


def setup_client(tmp_path):
    os.environ['DB_PATH'] = str(tmp_path / 'test.db')
    return app.test_client()


def test_health(tmp_path):
    client = setup_client(tmp_path)
    assert client.get('/health').status_code == 200
    assert client.get('/ready').status_code == 200


def test_task_lifecycle(tmp_path):
    client = setup_client(tmp_path)
    created = client.post('/tasks', json={'title': 'Deploy safely'})
    assert created.status_code == 201
    task_id = created.json['id']
    assert client.patch(f'/tasks/{task_id}', json={'done': True}).status_code == 200
    assert client.get('/tasks').json[0]['done'] is True
    assert client.delete(f'/tasks/{task_id}').status_code == 204


def test_validation(tmp_path):
    client = setup_client(tmp_path)
    assert client.post('/tasks', json={'title': ''}).status_code == 400
