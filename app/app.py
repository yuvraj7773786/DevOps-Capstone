from flask import Flask, jsonify, request
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
import sqlite3, os, time

app = Flask(__name__)
DB_PATH = os.getenv('DB_PATH', '/data/tasks.db')
REQUESTS = Counter('http_requests_total', 'HTTP requests', ['method', 'endpoint', 'status'])
LATENCY = Histogram('http_request_duration_seconds', 'Request latency')


def db():
    os.makedirs(os.path.dirname(DB_PATH) or '.', exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute('CREATE TABLE IF NOT EXISTS tasks (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0)')
    return conn

@app.before_request
def started():
    request._start_time = time.time()

@app.after_request
def metrics(response):
    endpoint = request.endpoint or 'unknown'
    REQUESTS.labels(request.method, endpoint, response.status_code).inc()
    if hasattr(request, '_start_time'):
        LATENCY.observe(time.time() - request._start_time)
    return response

@app.get('/')
def index():
    return jsonify(service='devops-task-api', version=os.getenv('APP_VERSION', 'dev'), message='Task API is running')

@app.get('/health')
def health():
    return jsonify(status='healthy'), 200

@app.get('/ready')
def ready():
    try:
        with db() as conn:
            conn.execute('SELECT 1')
        return jsonify(status='ready'), 200
    except Exception:
        return jsonify(status='not-ready'), 503

@app.get('/tasks')
def list_tasks():
    with db() as conn:
        rows = conn.execute('SELECT id, title, done FROM tasks ORDER BY id').fetchall()
    return jsonify([{'id': r[0], 'title': r[1], 'done': bool(r[2])} for r in rows])

@app.post('/tasks')
def create_task():
    payload = request.get_json(silent=True) or {}
    title = payload.get('title', '').strip()
    if not title or len(title) > 200:
        return jsonify(error='title must be 1-200 characters'), 400
    with db() as conn:
        cur = conn.execute('INSERT INTO tasks(title) VALUES (?)', (title,))
        task_id = cur.lastrowid
    return jsonify(id=task_id, title=title, done=False), 201

@app.patch('/tasks/<int:task_id>')
def update_task(task_id):
    payload = request.get_json(silent=True) or {}
    if 'done' not in payload or not isinstance(payload['done'], bool):
        return jsonify(error='done must be a boolean'), 400
    with db() as conn:
        cur = conn.execute('UPDATE tasks SET done=? WHERE id=?', (int(payload['done']), task_id))
        if cur.rowcount == 0:
            return jsonify(error='task not found'), 404
    return jsonify(id=task_id, done=payload['done'])

@app.delete('/tasks/<int:task_id>')
def delete_task(task_id):
    with db() as conn:
        cur = conn.execute('DELETE FROM tasks WHERE id=?', (task_id,))
    if cur.rowcount == 0:
        return jsonify(error='task not found'), 404
    return '', 204

@app.get('/metrics')
def metrics_endpoint():
    return generate_latest(), 200, {'Content-Type': CONTENT_TYPE_LATEST}


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.getenv('PORT', '5000')))
