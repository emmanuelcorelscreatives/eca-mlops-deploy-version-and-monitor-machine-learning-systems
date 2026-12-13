MLOps: Deploy, Version and Monitor Machine-Learning Systems — Lesson 39: Rollback
Resource: setup-rollback-lab.sh
Purpose: Creates the self-contained, local Docker Compose lab used in the demonstration. Docker documents Compose environment-file selection, service configuration, health waiting, image inspection, and container inspection. ([docs.docker.com](https://docs.docker.com/compose/how-tos/environment-variables/variable-interpolation?utm_source=openai))

#!/usr/bin/env bash
set -euo pipefail
mkdir -p rollback-lab/models rollback-lab/configs rollback-lab/releases
cd rollback-lab

cat > server.py <<'PY'
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer

with open('/app/model.json', encoding='utf-8') as file:
    model = json.load(file)
expected = os.environ['EXPECTED_MODEL_VERSION']
threshold = float(os.environ['DECISION_THRESHOLD'])
if model['version'] != expected:
    raise RuntimeError('Model and configuration versions do not match')

class Handler(BaseHTTPRequestHandler):
    def reply(self, status, body):
        payload = json.dumps(body).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        if self.path != '/health':
            self.reply(404, {'error': 'not found'})
            return
        self.reply(200, {'status': 'ok', 'model_version': model['version']})

    def do_POST(self):
        if self.path != '/predict':
            self.reply(404, {'error': 'not found'})
            return
        try:
            length = int(self.headers.get('Content-Length', '0'))
            request = json.loads(self.rfile.read(length))
            value = request['feature']
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError('feature must be a number')
            score = round(float(model['weight']) * value + float(model['bias']), 3)
        except (ValueError, KeyError, TypeError, json.JSONDecodeError):
            self.reply(400, {'error': 'invalid request'})
            return
        self.reply(200, {
            'model_version': model['version'],
            'score': score,
            'decision': 'positive' if score >= threshold else 'negative'
        })

HTTPServer(('0.0.0.0', 8000), Handler).serve_forever()
PY

cat > Dockerfile <<'DOCKER'
FROM python:3.12-slim
ARG MODEL_FILE
WORKDIR /app
COPY server.py /app/server.py
COPY models/${MODEL_FILE} /app/model.json
CMD ["python", "-u", "/app/server.py"]
DOCKER

cat > models/good.json <<'JSON'
{"version":"good-1","weight":0.01,"bias":0.0}
JSON
cat > models/candidate.json <<'JSON'
{"version":"candidate-2","weight":0.008,"bias":0.0}
JSON

cat > configs/good.env <<'ENV'
EXPECTED_MODEL_VERSION=good-1
DECISION_THRESHOLD=0.50
ENV
cat > configs/candidate.env <<'ENV'
EXPECTED_MODEL_VERSION=candidate-2
DECISION_THRESHOLD=0.70
ENV
cat > releases/good.env <<'ENV'
IMAGE_REF=rollback-demo:good
CONFIG_FILE=./configs/good.env
ENV
cat > releases/candidate.env <<'ENV'
IMAGE_REF=rollback-demo:candidate
CONFIG_FILE=./configs/candidate.env
ENV

cat > compose.yaml <<'YAML'
name: rollback-lab
services:
  predictor:
    image: ${IMAGE_REF:?set IMAGE_REF}
    pull_policy: never
    env_file:
      - ${CONFIG_FILE:?set CONFIG_FILE}
    ports:
      - "127.0.0.1:8787:8000"
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2).read()"]
      interval: 3s
      timeout: 2s
      retries: 5
      start_period: 2s
YAML

docker build --build-arg MODEL_FILE=good.json -t rollback-demo:good .
docker build --build-arg MODEL_FILE=candidate.json -t rollback-demo:candidate .
printf '\nLab prepared in %s\n' "$PWD"


Verified course plan date: 2026-11-04