import os
import time

import psycopg2
from flask import Flask, jsonify, request

app = Flask(__name__)


def get_conn():
    return psycopg2.connect(
        host=os.environ['DB_HOST'],
        dbname=os.environ['POSTGRES_DB'],
        user=os.environ['POSTGRES_USER'],
        password=os.environ['POSTGRES_PASSWORD'],
    )


def init_db():
    
    for attempt in range(10):
        try:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute(
                'CREATE TABLE IF NOT EXISTS submissions ('
                'id SERIAL PRIMARY KEY, name TEXT NOT NULL, '
                'email TEXT NOT NULL, message TEXT NOT NULL, '
                'created_at TIMESTAMP DEFAULT NOW())'
            )
            conn.commit()
            cur.close()
            conn.close()
            return
        except psycopg2.OperationalError as err:
            print('database not ready:', err, flush=True)
            time.sleep(2)
    raise RuntimeError('database never became ready')


init_db()


@app.get('/api/health')
def health():
    try:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute('SELECT 1')
        cur.close()
        conn.close()
        return jsonify(status='ok'), 200
    except Exception:
        return jsonify(status='database unreachable'), 503


@app.get('/api/version')
def version():
    return jsonify(version=os.environ.get('APP_VERSION', 'unknown'))


@app.post('/api/submissions')
def add_submission():
    data = request.get_json(silent=True) or {}
    name = (data.get('name') or '').strip()
    email = (data.get('email') or '').strip()
    message = (data.get('message') or '').strip()
    if not (name and email and message):
        return jsonify(error='All fields are required'), 400
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        'INSERT INTO submissions (name, email, message) VALUES (%s, %s, %s)',
        (name, email, message),
    )
    conn.commit()
    cur.close()
    conn.close()
    return jsonify(status='saved'), 201


@app.get('/api/submissions')
def list_submissions():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute('SELECT name, email, message FROM submissions ORDER BY id DESC LIMIT 10')
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify([{'name': r[0], 'email': r[1], 'message': r[2]} for r in rows])