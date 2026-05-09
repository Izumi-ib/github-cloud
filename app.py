from flask import Flask, jsonify
import os
import socket
import time

app = Flask(__name__)
START_TIME = time.time()

@app.route('/')
def hello():
    version = os.environ.get('APP_VERSION', 'v1.0')
    hostname = socket.gethostname()
    return f"Hello from Cloud Project! Version: {version}, Pod: {hostname} [CI/CD]\n"

@app.route('/health')
def health():
    return jsonify(status='ok', uptime=round(time.time() - START_TIME, 1)), 200

@app.route('/info')
def info():
    return jsonify(
        version=os.environ.get('APP_VERSION', 'v1.0'),
        pod=socket.gethostname(),
        uptime=round(time.time() - START_TIME, 1)
    ), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
