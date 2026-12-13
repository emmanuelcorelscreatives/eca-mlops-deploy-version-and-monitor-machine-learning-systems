MLOps: Deploy, Version and Monitor Machine-Learning Systems — Lesson 42: Guided build: Rollback and incident response
Resource: setup.sh
Purpose: Creates a self-contained local rollback simulation, its verification scripts, and its evidence directory. Save the content as setup.sh and run it from an empty working directory.

#!/usr/bin/env bash
set -euo pipefail
mkdir -p rollback-lab/models rollback-lab/evidence
cd rollback-lab
cat > models/good.json <<'EOF'
{"model_version":"good-v1","weight":2}
EOF
cat > models/bad.json <<'EOF'
{"model_version":"bad-v2","weight":3}
EOF
cat > good.json <<'EOF'
{"config_version":"good-config-v1","model_version":"good-v1","schema":"amount-v1","scale":1}
EOF
cat > bad.json <<'EOF'
{"config_version":"bad-config-v1","model_version":"bad-v2","schema":"amount-v1","scale":2}
EOF
printf 'SERVICE_IMAGE=rollback-lab:good\n' > good.env
printf 'SERVICE_IMAGE=rollback-lab:bad\n' > bad.env
cat > Dockerfile <<'EOF'
FROM python:3.12-slim
WORKDIR /app
COPY app.py /app/app.py
ARG MODEL_FILE
COPY ${MODEL_FILE} /app/model.json
EXPOSE 8000
CMD ["python", "-u", "/app/app.py"]
EOF
cat > compose.yaml <<'EOF'
services:
  api:
    image: ${SERVICE_IMAGE:?Set SERVICE_IMAGE}
    pull_policy: never
    ports:
      - "127.0.0.1:8000:8000"
    volumes:
      - ./deploy.json:/app/deploy.json:ro
EOF
cat > app.py <<'EOF'
import json
import math
from http.server import BaseHTTPRequestHandler, HTTPServer

with open('/app/model.json', encoding='utf-8') as f:
    model = json.load(f)
with open('/app/deploy.json', encoding='utf-8') as f:
    config = json.load(f)

class Handler(BaseHTTPRequestHandler):
    def send_json(self, status, value):
        body = json.dumps(value, sort_keys=True).encode()
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path != '/health':
            return self.send_json(404, {'error': 'not found'})
        compatible = (model['model_version'] == config['model_version']
                      and config['schema'] == 'amount-v1')
        self.send_json(200 if compatible else 503, {
            'ready': compatible,
            'model_version': model['model_version'],
            'config_version': config['config_version']})

    def do_POST(self):
        if self.path != '/predict':
            return self.send_json(404, {'error': 'not found'})
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if length < 1 or length > 4096:
                raise ValueError('invalid body size')
            payload = json.loads(self.rfile.read(length))
            if not isinstance(payload, dict) or set(payload) != {'amount'}:
                raise ValueError('expected only amount')
            amount = payload['amount']
            if isinstance(amount, bool) or not isinstance(amount, (int, float)) or not math.isfinite(amount):
                raise ValueError('amount must be a finite number')
        except (ValueError, TypeError, json.JSONDecodeError):
            return self.send_json(400, {'error': 'invalid request'})
        if model['model_version'] != config['model_version'] or config['schema'] != 'amount-v1':
            return self.send_json(503, {'error': 'artifact and configuration incompatible'})
        self.send_json(200, {
            'prediction': amount * model['weight'] * config['scale'],
            'model_version': model['model_version'],
            'config_version': config['config_version']})

print('starting', model['model_version'], config['config_version'], flush=True)
HTTPServer(('0.0.0.0', 8000), Handler).serve_forever()
EOF
cat > verify.py <<'EOF'
import json
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

stage, output = sys.argv[1:3]
expected_pair = ('bad-v2', 'bad-config-v1') if stage == 'candidate' else ('good-v1', 'good-config-v1')
base = 'http://127.0.0.1:8000'
record = {'stage': stage, 'time_utc': datetime.now(timezone.utc).isoformat(), 'checks': {}}

def request(path, payload=None):
    data = None if payload is None else json.dumps(payload).encode()
    req = urllib.request.Request(base + path, data=data,
                                 headers={'Content-Type': 'application/json'} if data else {},
                                 method='POST' if data else 'GET')
    try:
        with urllib.request.urlopen(req, timeout=5) as response:
            return response.status, json.load(response)
    except urllib.error.HTTPError as error:
        return error.code, json.load(error)

def check(name, method, path, payload, expected, observed, passed):
    record['checks'][name] = {'method': method, 'path': path, 'input': payload,
                              'expected': expected, 'observed': observed, 'pass': passed}

try:
    status, body = request('/health')
    check('health', 'GET', '/health', None, {'status': 200, 'ready': True},
          {'status': status, 'body': body}, status == 200 and body.get('ready') is True)
    check('identity', 'GET', '/health', None,
          {'model_version': expected_pair[0], 'config_version': expected_pair[1]},
          {'model_version': body.get('model_version'), 'config_version': body.get('config_version')},
          (body.get('model_version'), body.get('config_version')) == expected_pair)
    invalid = {'wrong_feature': 4}
    status, body = request('/predict', invalid)
    check('compatibility', 'POST', '/predict', invalid, {'status': 400},
          {'status': status, 'body': body}, status == 400)
    valid = {'amount': 4}
    status, body = request('/predict', valid)
    check('prediction', 'POST', '/predict', valid,
          {'status': 200, 'prediction': 8, 'model_version': expected_pair[0],
           'config_version': expected_pair[1]},
          {'status': status, 'body': body},
          status == 200 and body.get('prediction') == 8
          and (body.get('model_version'), body.get('config_version')) == expected_pair)
except Exception as error:
    record['request_error'] = str(error)

record['pass'] = len(record['checks']) == 4 and all(c['pass'] for c in record['checks'].values())
Path(output).parent.mkdir(parents=True, exist_ok=True)
Path(output).write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
print(stage, 'PASS' if record['pass'] else 'FAIL', 'record:', output)
for name, item in record['checks'].items():
    print(name, 'PASS' if item['pass'] else 'FAIL')
if 'request_error' in record:
    print('request error:', record['request_error'])
sys.exit(2 if 'request_error' in record else 0 if record['pass'] else 1)
EOF
cat > snapshot.py <<'EOF'
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

stage = sys.argv[1]
out = Path('evidence')
out.mkdir(exist_ok=True)
def run(*args):
    return subprocess.check_output(args, text=True).strip()
container_id = run('docker', 'compose', 'ps', '-q', 'api')
if not container_id:
    raise SystemExit('No running api container')
config = Path('deploy.json').read_bytes()
record = {
    'stage': stage,
    'time_utc': datetime.now(timezone.utc).isoformat(),
    'container_id': container_id,
    'image_id': run('docker', 'inspect', '--format={{.Image}}', container_id),
    'configuration_sha256': hashlib.sha256(config).hexdigest(),
    'selected_image': Path('.env').read_text(encoding='utf-8').strip(),
    'recovery_action': 'docker compose up -d --force-recreate --no-deps --pull never api'
}
(out / f'{stage}-snapshot.json').write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
(out / f'{stage}-deploy.json').write_bytes(config)
(out / f'{stage}-compose.txt').write_text(run('docker', 'compose', 'config') + '\n', encoding='utf-8')
(out / f'{stage}-logs.txt').write_text(
    run('docker', 'logs', '--timestamps', container_id) + '\n', encoding='utf-8')
print(json.dumps(record, indent=2))
EOF
cat > compare.py <<'EOF'
import json
from pathlib import Path

def load(name):
    return json.loads(Path('evidence', name).read_text(encoding='utf-8'))
base = load('baseline-snapshot.json')
bad = load('candidate-snapshot.json')
good = load('recovered-snapshot.json')
b = load('baseline-check.json')
c = load('candidate-check.json')
r = load('recovered-check.json')
checks = {
    'baseline passed': b['pass'],
    'candidate health, identity, and compatibility passed': all(
        c['checks'][key]['pass'] for key in ('health', 'identity', 'compatibility')),
    'candidate prediction failed': not c['checks']['prediction']['pass'],
    'candidate ran a different image': bad['image_id'] != base['image_id'],
    'recovered image matches baseline': good['image_id'] == base['image_id'],
    'recovered configuration matches baseline': good['configuration_sha256'] == base['configuration_sha256'],
    'candidate container was replaced': good['container_id'] != bad['container_id'],
    'recovered checks passed': r['pass'],
    'timeline is ordered': base['time_utc'] < bad['time_utc'] < good['time_utc']
}
for name, passed in checks.items():
    print(('PASS' if passed else 'FAIL'), name)
raise SystemExit(0 if all(checks.values()) else 1)
EOF
printf 'Created rollback-lab. Change into that directory before building images.\n'

Verified course plan date: 2026-11-04