import hashlib
import json
import math
import sys
import threading
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import ProxyHandler, Request, build_opener

ROOT = Path('rollback_lab')


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2) + '\n', encoding='utf-8')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare():
    ROOT.mkdir()
    (ROOT / 'artifacts').mkdir()
    (ROOT / 'evidence').mkdir()
    write_json(ROOT / 'artifacts' / 'baseline.json', {
        'version': 'baseline-v1', 'feature': 'income', 'score': 0.75
    })
    write_json(ROOT / 'deployment.json', {
        'claimed_restored_version': 'baseline-v1',
        'artifact': 'artifacts/baseline.json',
        'feature': 'income_usd'
    })
    print('Prepared rollback_lab without replacing existing evidence.')
    return 0


def request(base, path, payload=None):
    data = None if payload is None else json.dumps(payload).encode('utf-8')
    req = Request(
        base + path, data=data,
        headers={'Content-Type': 'application/json'} if data is not None else {},
        method='POST' if data is not None else 'GET'
    )
    try:
        with build_opener(ProxyHandler({})).open(req, timeout=5) as response:
            return {'status': response.status, 'body': json.load(response)}
    except HTTPError as error:
        with error:
            return {'status': error.code, 'body': json.load(error)}


def check(phase):
    if phase not in ('failed', 'restored'):
        raise ValueError('Choose failed or restored.')
    if (ROOT / 'evidence' / (phase + '.json')).exists():
        raise ValueError('Preserve existing phase evidence; use a fresh workspace.')
    config_path = ROOT / 'deployment.json'
    artifact_path = ROOT / 'artifacts' / 'baseline.json'
    config = read_json(config_path)
    if config['artifact'] != 'artifacts/baseline.json':
        raise ValueError('Deployment no longer references the baseline artifact.')
    artifact = read_json(artifact_path)
    ready = config['feature'] == artifact['feature']

    class Handler(BaseHTTPRequestHandler):
        def send_json(self, status, body):
            encoded = json.dumps(body).encode('utf-8')
            self.send_response(status)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(encoded)))
            self.end_headers()
            self.wfile.write(encoded)

        def do_GET(self):
            if self.path == '/health':
                self.send_json(200 if ready else 503, {
                    'status': 'ready' if ready else 'not_ready',
                    'version': artifact['version']
                })
            elif self.path == '/contract':
                self.send_json(200, {
                    'version': artifact['version'], 'feature': config['feature']
                })
            else:
                self.send_json(404, {'error': 'not_found'})

        def do_POST(self):
            if self.path != '/predict':
                self.send_json(404, {'error': 'not_found'})
                return
            if not ready:
                self.send_json(503, {'error': 'artifact_configuration_mismatch'})
                return
            try:
                size = int(self.headers.get('Content-Length', '0'))
                if not 0 < size <= 4096:
                    raise ValueError('invalid body size')
                payload = json.loads(self.rfile.read(size))
            except (ValueError, json.JSONDecodeError):
                self.send_json(422, {'error': 'invalid_input'})
                return
            feature = artifact['feature']
            if not isinstance(payload, dict) or set(payload) != {feature} or (
                isinstance(payload[feature], bool) or
                not isinstance(payload[feature], (int, float)) or
                not -1e100 <= payload[feature] <= 1e100 or
                not math.isfinite(payload[feature])
            ):
                self.send_json(422, {'error': 'invalid_input'})
                return
            self.send_json(200, {
                'version': artifact['version'], 'score': artifact['score']
            })

        def log_message(self, format, *args):
            pass

    server = HTTPServer(('127.0.0.1', 0), Handler)
    worker = threading.Thread(target=server.serve_forever, daemon=True)
    worker.start()
    base = 'http://127.0.0.1:' + str(server.server_address[1])
    try:
        actual = {
            'health': request(base, '/health'),
            'contract': request(base, '/contract'),
            'invalid_input': request(base, '/predict', {}),
            'prediction': request(base, '/predict', {'income': 50.0})
        }
    finally:
        server.shutdown()
        server.server_close()
        worker.join()

    expected = {
        'health': {'status': 200, 'body': {
            'status': 'ready', 'version': 'baseline-v1'}},
        'contract': {'status': 200, 'body': {
            'version': 'baseline-v1', 'feature': 'income'}},
        'invalid_input': {'status': 422, 'body': {'error': 'invalid_input'}},
        'prediction': {'status': 200, 'body': {
            'version': 'baseline-v1', 'score': 0.75}}
    }
    checks = {
        'health': actual['health'] == expected['health'],
        'compatibility': (
            actual['contract'] == expected['contract'] and
            actual['invalid_input'] == expected['invalid_input']
        ),
        'prediction': actual['prediction'] == expected['prediction']
    }
    record = {
        'phase': phase,
        'checked_at_utc': datetime.now(timezone.utc).isoformat(),
        'config': config,
        'deployment_sha256': digest(config_path),
        'artifact_sha256': digest(artifact_path),
        'expected': expected,
        'actual': actual,
        'checks': checks,
        'all_pass': all(checks.values())
    }
    write_json(ROOT / 'evidence' / (phase + '.json'), record)
    print(json.dumps({
        'phase': phase, 'checks': checks, 'all_pass': record['all_pass'],
        'evidence': str(ROOT / 'evidence' / (phase + '.json'))
    }, indent=2))
    return 0 if record['all_pass'] else 2


def repair():
    failed = read_json(ROOT / 'evidence' / 'failed.json')
    if failed['all_pass']:
        raise ValueError('The recorded failed check passed; inspect it first.')
    config_path = ROOT / 'deployment.json'
    artifact_path = ROOT / 'artifacts' / 'baseline.json'
    if digest(config_path) != failed['deployment_sha256']:
        raise ValueError('Deployment changed after the failed check.')
    if digest(artifact_path) != failed['artifact_sha256']:
        raise ValueError('Baseline artifact changed after the failed check.')
    before = read_json(config_path)
    after = dict(before)
    after['feature'] = read_json(artifact_path)['feature']
    if before == after:
        raise ValueError('No feature mismatch remains to repair.')
    write_json(config_path, after)
    change = {
        'before': before, 'after': after,
        'artifact_sha256': digest(artifact_path),
        'reason': 'Baseline artifact expects income; restored configuration advertised income_usd.'
    }
    write_json(ROOT / 'evidence' / 'change.json', change)
    print(json.dumps({'changed': change, 'evidence': 'rollback_lab/evidence/change.json'}, indent=2))
    return 0


def report():
    failed = read_json(ROOT / 'evidence' / 'failed.json')
    change = read_json(ROOT / 'evidence' / 'change.json')
    restored = read_json(ROOT / 'evidence' / 'restored.json')
    checks = {
        'failed_state_recorded': not failed['all_pass'],
        'restored_state_passed': restored['all_pass'],
        'configuration_history_matches': (
            failed['config'] == change['before'] and
            restored['config'] == change['after']
        ),
        'baseline_artifact_unchanged': (
            failed['artifact_sha256'] == change['artifact_sha256'] ==
            restored['artifact_sha256'] == digest(ROOT / 'artifacts' / 'baseline.json')
        )
    }
    print(json.dumps({
        'checks': checks, 'complete': all(checks.values()),
        'reason': change['reason']
    }, indent=2))
    return 0 if all(checks.values()) else 2


if __name__ == '__main__':
    if sys.argv[1:] == ['prepare']:
        code = prepare()
    elif sys.argv[1:3] == ['check', 'failed'] and len(sys.argv) == 3:
        code = check('failed')
    elif sys.argv[1:3] == ['check', 'restored'] and len(sys.argv) == 3:
        code = check('restored')
    elif sys.argv[1:] == ['repair']:
        code = repair()
    elif sys.argv[1:] == ['report']:
        code = report()
    else:
        print('Usage: python rollback_lab.py prepare|check failed|repair|check restored|report')
        code = 2
    sys.exit(code)


