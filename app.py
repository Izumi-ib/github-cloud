from flask import Flask
import os
import socket

app = Flask(__name__)

@app.route('/')
def hello():
    version = os.environ.get('APP_VERSION', 'v1.0')
    return f"Hello from Cloud Project! Version: {version}, Pod: {socket.gethostname()}\n"

@app.route('/health')
def health():
    return {'status': 'ok'}, 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
