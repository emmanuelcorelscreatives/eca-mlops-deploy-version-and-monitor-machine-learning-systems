import argparse
import csv
import hashlib
import json
import math
import sys
import threading
from datetime import datetime, timezone
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def path(name):
    target = (ROOT / name).resolve()
    require(target.is_relative_to(ROOT.resolve()), 'Path escapes exercise workspace.')
    return target

def write(name, value):
    target = path(name)
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_suffix(target.suffix + '.tmp')
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n', encoding='utf-8')
    temporary.replace(target)

def read(name):
    return json.loads(path(name).read_text(encoding='utf-8'))

def digest(name):
    return hashlib.sha256(path(name).read_bytes()).hexdigest()

def require(condition, message):
    if not condition:
        raise ValueError(message)

def records(name):
    with path(name).open(newline='', encoding='utf-8') as stream:
        return [{key: float(value) if key != 'label' else int(value)
                 for key, value in row.items()} for row in csv.DictReader(stream)]

def init():
    files = {
        'snapshots/train_v1.csv': 'vibration,temperature,label\n0.10,25,0\n0.20,27,0\n0.30,28,0\n0.70,70,1\n0.80,72,1\n0.90,75,1\n',
        'snapshots/train_v2.csv': 'vibration,temperature,label\n0.10,25,0\n0.20,27,0\n0.30,28,0\n0.45,35,0\n0.55,60,1\n0.70,70,1\n0.80,72,1\n0.90,75,1\n',
        'snapshots/holdout.csv': 'vibration,temperature,label\n0.15,26,0\n0.40,32,0\n0.65,68,1\n0.85,73,1\n',
        'README.md': '# Maintenance-review exercise\n\nPurpose: prioritize a human maintenance review; do not issue an automatic repair order. The data, approval actor, traffic, and incident are simulated.\n\nSetup: Python 3.10 or later. Run: python capstone.py init; python capstone.py build; python capstone.py gate --bad-digest; python capstone.py gate; python capstone.py approve --actor exercise-operator; python capstone.py exercise; python capstone.py monitor; python capstone.py accept. A separate manual serving check uses python capstone.py serve and python capstone.py probe --port PORT in two terminals (use the printed port).\n\nArtifacts and numbered evidence live in artifacts/, manifests/, and evidence/. release.json selects the serving version. Keep the original snapshots and manifests with the submission.\n',
        'HANDOVER.md': '# Operating handover\n\nOwner: assign a real service owner before an actual deployment. For an unavailable artifact, preserve release.json and service evidence, select the previously approved compatible version, and verify health and a contract-compatible prediction. Escalate before changing data or training code. Review rejected requests and input distributions separately from outcomes; no outcome labels are collected by this exercise. Next improvement: connect delayed, appropriately protected outcome labels and verify their coverage.\n'
    }
    for name, text in files.items():
        target = path(name)
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            target.write_text(text, encoding='utf-8')
    if not path('contract.json').exists():
        write('contract.json', {
            'purpose': 'Prioritize a human maintenance review',
            'request': {'vibration': 'required finite number from 0 to 1',
                        'temperature': 'required finite number from 0 to 100',
                        'extra_fields': 'rejected'},
            'response': {'prediction': '0 or 1; 1 means review priority',
                         'model_version': 'artifact version used for this response'},
            'invalid_request': 422, 'unavailable_artifact': 503
        })
    print('Initialized exercise documents and snapshots.')

def fit(rows):
    groups = [[r for r in rows if r['label'] == label] for label in (0, 1)]
    require(all(groups), 'Each class needs training examples.')
    return {'centroids': [
        [sum(r['vibration'] for r in group) / len(group),
         sum(r['temperature'] / 100 for r in group) / len(group)]
        for group in groups]}

def predict(model, values):
    point = [values['vibration'], values['temperature'] / 100]
    distances = [sum((a - b) ** 2 for a, b in zip(point, center))
                 for center in model['centroids']]
    return int(distances[1] < distances[0])

def validate(payload):
    require(isinstance(payload, dict) and set(payload) == {'vibration', 'temperature'},
            'Exactly vibration and temperature are required.')
    for key, upper in [('vibration', 1), ('temperature', 100)]:
        value = payload[key]
        require(isinstance(value, (int, float)) and not isinstance(value, bool)
                and 0 <= value <= upper and math.isfinite(value),
                key + ' is outside its numeric contract.')
    return payload

def manifest(version):
    return read('manifests/' + version + '.json')

def checked(version, expected=None):
    record = manifest(version)
    artifact = record['artifact']
    require(record['version'] == version, 'Manifest version mismatch.')
    require(digest(artifact) == record['artifact_sha256'], 'Artifact digest mismatch.')
    require(digest(record['training_data']) == record['training_sha256'],
            'Training snapshot digest mismatch.')
    require(digest('capstone.py') == record['code_sha256'], 'Code digest mismatch.')
    if expected is not None:
        require(expected == record['artifact_sha256'], 'Release digest mismatch.')
    require(digest('contract.json') == record['contract_sha256'], 'Contract digest mismatch.')
    require(record['python'] == sys.version.split()[0], 'Python environment mismatch.')
    model = read(artifact)
    require(isinstance(model, dict) and set(model) == {'centroids'}
            and isinstance(model['centroids'], list) and len(model['centroids']) == 2
            and all(isinstance(center, list) and len(center) == 2
                    and all(type(value) in (int, float) and math.isfinite(value)
                            for value in center) for center in model['centroids']),
            'Invalid centroid artifact.')
    return model

def build():
    require(not path('manifests/v1.json').exists() and not path('manifests/v2.json').exists(),
            'Preserve existing builds; use a new isolated workspace.')
    require(path('contract.json').exists(), 'Run init first.')
    for version in ('v1', 'v2'):
        source = 'snapshots/train_' + version + '.csv'
        artifact = 'artifacts/' + version + '.json'
        write(artifact, fit(records(source)))
        write('manifests/' + version + '.json', {
            'version': version, 'artifact': artifact,
            'artifact_sha256': digest(artifact),
            'training_data': source, 'training_sha256': digest(source),
            'code_sha256': digest('capstone.py'),
            'contract_sha256': digest('contract.json'),
            'python': sys.version.split()[0],
            'method': 'two-class nearest centroid; temperature divided by 100'
        })
    if not path('release.json').exists():
        write('release.json', {'version': 'v1',
                               'artifact_sha256': manifest('v1')['artifact_sha256']})
    write('evidence/02_versions.json', {'v1': manifest('v1'), 'v2': manifest('v2'),
                                         'holdout_sha256': digest('snapshots/holdout.csv'),
              'candidate_manifest_sha256': digest('manifests/v2.json'),
              'baseline_manifest_sha256': digest('manifests/v1.json'),
              'contract_sha256': digest('contract.json'),
              'code_sha256': digest('capstone.py'),
              'time_utc': datetime.now(timezone.utc).isoformat()})
    print('Built v1 and v2; release selection left unchanged if already present.')

class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass
    def send(self, status, body):
        data = json.dumps(body, sort_keys=True).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    def selection(self):
        if self.server.staged_selection is not None:
            return self.server.staged_selection
        return read('release.json')
    def do_GET(self):
        if self.path != '/health':
            return self.send(404, {'error': 'not found'})
        try:
            selection = self.selection()
            checked(selection['version'], selection['artifact_sha256'])
            self.send(200, {'status': 'ready', 'model_version': selection['version'],
                            'artifact_sha256': selection['artifact_sha256']})
        except (OSError, KeyError, ValueError, TypeError, OverflowError) as error:
            self.send(503, {'error': 'model unavailable', 'detail': str(error)})
    def do_POST(self):
        if self.path != '/predict':
            return self.send(404, {'error': 'not found'})
        try:
            selection = self.selection()
            model = checked(selection['version'], selection['artifact_sha256'])
        except (OSError, KeyError, ValueError, TypeError, OverflowError) as error:
            with path('requests.jsonl').open('a', encoding='utf-8') as log:
                log.write(json.dumps({'status': 503, 'version': None}) + '\n')
            return self.send(503, {'error': 'model unavailable'})
        try:
            length = int(self.headers.get('Content-Length', '0'))
            require(0 < length <= 4096, 'Invalid request size.')
            body = json.loads(self.rfile.read(length))
            values = validate(body)
        except (ValueError, TypeError, KeyError, json.JSONDecodeError):
            with path('requests.jsonl').open('a', encoding='utf-8') as log:
                log.write(json.dumps({'status': 422, 'version': selection['version']}) + '\n')
            return self.send(422, {'error': 'invalid input'})
        with path('requests.jsonl').open('a', encoding='utf-8') as log:
            log.write(json.dumps({'status': 200, 'version': selection['version'],
                                  'vibration': values['vibration']}) + '\n')
        self.send(200, {'prediction': predict(model, values),
                        'model_version': selection['version'],
                        'artifact_sha256': selection['artifact_sha256']})

def call(port, endpoint, payload=None):
    data = None if payload is None else json.dumps(payload).encode('utf-8')
    request = urllib.request.Request('http://127.0.0.1:' + str(port) + endpoint,
                                     data=data, headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(request, timeout=3) as response:
            return response.status, json.load(response)
    except urllib.error.HTTPError as error:
        with error:
            return error.code, json.load(error)

def with_server(action, staged_selection=None):
    server = HTTPServer(('127.0.0.1', 0), Handler)
    server.staged_selection = staged_selection
    worker = threading.Thread(target=lambda: server.serve_forever(poll_interval=0.05), daemon=True)
    worker.start()
    try:
        return action(server.server_port)
    finally:
        server.shutdown()
        server.server_close()
        worker.join()

def service_checks(port, version):
    healthy = call(port, '/health')
    valid = call(port, '/predict', {'vibration': 0.8, 'temperature': 72})
    invalid = call(port, '/predict', {'vibration': 0.8})
    expected_digest = manifest(version)['artifact_sha256']
    require(healthy[0] == 200 and healthy[1] == {'status': 'ready', 'model_version': version,
                                                  'artifact_sha256': expected_digest},
            'Health/version check failed.')
    require(valid[0] == 200 and valid[1]['model_version'] == version
            and valid[1]['artifact_sha256'] == expected_digest
            and type(valid[1]['prediction']) is int and valid[1]['prediction'] == 1, 'Prediction/version check failed.')
    require(invalid == (422, {'error': 'invalid input'}), 'Invalid request was accepted.')
    return {'health': healthy[0], 'prediction': valid[0],
            'invalid_input': invalid[0], 'model_version': version,
            'prediction_value': valid[1]['prediction'],
            'artifact_sha256': valid[1]['artifact_sha256']}

def gate(bad_digest=False):
    name = 'evidence/04_rejected.json' if bad_digest else 'evidence/05_passed.json'
    require(not path(name).exists(), 'Preserve existing gate evidence; use a new workspace.')
    result = {'status': 'failed', 'candidate': 'v2',
              'candidate_sha256': manifest('v2')['artifact_sha256'],
              'holdout_sha256': digest('snapshots/holdout.csv'),
              'candidate_manifest_sha256': digest('manifests/v2.json'),
              'baseline_manifest_sha256': digest('manifests/v1.json'),
              'contract_sha256': digest('contract.json'),
              'code_sha256': digest('capstone.py'),
              'time_utc': datetime.now(timezone.utc).isoformat()}
    try:
        baseline = checked('v1')
        expected = manifest('v2')['artifact_sha256']
        # Inject only the expected release digest, not a new artifact.
        candidate = checked('v2', 'incorrect-digest' if bad_digest else expected)
        holdout = records('snapshots/holdout.csv')
        scores = {}
        for version, model in [('v1', baseline), ('v2', candidate)]:
            scores[version] = sum(predict(model, row) == row['label']
                                  for row in holdout) / len(holdout)
        require(scores['v2'] >= 0.75 and scores['v2'] >= scores['v1'],
                'Candidate did not meet the held-out gate.')
        result['service_checks'] = with_server(
            lambda port: service_checks(port, 'v2'),
            staged_selection={'version': 'v2', 'artifact_sha256': expected})
        result.update(status='passed', heldout_accuracy=scores,
                      holdout_count=len(holdout))
    except (OSError, KeyError, ValueError, TypeError, OverflowError) as error:
        result['reason'] = str(error)
    write(name, result)
    print(json.dumps(result, indent=2))
    require(result['status'] == ('failed' if bad_digest else 'passed'),
            'Gate did not produce its expected result.')
    if bad_digest:
        raise SystemExit(1)

def current_gate():
    passed = read('evidence/05_passed.json')
    require(passed['status'] == 'passed' and passed['candidate'] == 'v2'
            and passed['candidate_sha256'] == manifest('v2')['artifact_sha256']
            and passed['candidate_manifest_sha256'] == digest('manifests/v2.json')
            and passed['baseline_manifest_sha256'] == digest('manifests/v1.json')
            and passed['holdout_sha256'] == digest('snapshots/holdout.csv')
            and passed['contract_sha256'] == digest('contract.json')
            and passed['code_sha256'] == digest('capstone.py')
            and passed['service_checks'] == {'health': 200, 'prediction': 200,
                'invalid_input': 422, 'model_version': 'v2', 'prediction_value': 1,
                'artifact_sha256': manifest('v2')['artifact_sha256']}, 'Stale or mismatched gate.')
    checked('v1')
    checked('v2')
    return passed

def approve(actor):
    require(actor.strip(), 'Provide an actor string.')
    require(not path('evidence/06_decision.json').exists(), 'Preserve the existing decision.')
    current_gate()
    candidate = manifest('v2')
    decision = {'decision': 'select v2 for local exercise', 'actor': actor,
                'version': 'v2', 'artifact_sha256': candidate['artifact_sha256'],
                'gate_evidence': 'evidence/05_passed.json',
                'gate_sha256': digest('evidence/05_passed.json'),
                'time_utc': datetime.now(timezone.utc).isoformat(),
                'rationale': 'Candidate met held-out and compatibility checks; exercise only.'}
    write('evidence/06_decision.json', decision)
    write('release.json', {'version': 'v2',
                           'artifact_sha256': candidate['artifact_sha256']})
    print('Selected v2 for the local exercise.')

def exercise():
    require(not path('evidence/08_recovery.json').exists(), 'Preserve recovery evidence.')
    current_gate()
    decision = read('evidence/06_decision.json')
    require(decision['gate_sha256'] == digest('evidence/05_passed.json')
            and decision['version'] == 'v2' and decision['actor'].strip()
            and decision['artifact_sha256'] == manifest('v2')['artifact_sha256'],
            'Decision gate changed or candidate identity mismatched.')
    require(read('release.json') == {'version': 'v2',
            'artifact_sha256': manifest('v2')['artifact_sha256']}, 'Select approved v2 first.')
    def run(port):
        before = service_checks(port, 'v2')
        original = read('release.json')
        checked('v1')
        baseline = manifest('v1')
        try:
            write('release.json', {'version': 'missing-artifact',
                                   'artifact_sha256': 'incorrect-digest'})
            failed_health = call(port, '/health')
            failed_prediction = call(port, '/predict',
                                     {'vibration': 0.8, 'temperature': 72})
            require(failed_health[0] == 503 and failed_prediction[0] == 503,
                    'Broken selection did not fail safely.')
        finally:
            write('release.json', {'version': 'v1',
                                   'artifact_sha256': baseline['artifact_sha256']})
        restored = service_checks(port, 'v1')
        return {'exercise': True, 'before': before,
                'broken_release': {'health': failed_health[0],
                                   'prediction': failed_prediction[0]},
                'restored': restored, 'restored_artifact_sha256': baseline['artifact_sha256'],
                'previous_candidate_sha256': original['artifact_sha256']}
    result = with_server(run)
    write('evidence/08_recovery.json', result)
    print(json.dumps(result, indent=2))

def monitoring_report():
    lines = path('requests.jsonl').read_text(encoding='utf-8').splitlines()
    events = [json.loads(line) for line in lines if line.strip()]
    valid = [event for event in events if event['status'] == 200]
    reference = records('snapshots/train_v1.csv')
    result = {'source': 'scripted local exercise requests',
              'accepted_requests': len(valid),
              'rejected_requests': sum(event['status'] == 422 for event in events),
              'unavailable_requests': sum(event['status'] == 503 for event in events),
              'total_requests': len(events),
              'request_log_sha256': digest('requests.jsonl'),
              'reference_sha256': digest('snapshots/train_v1.csv'),
              'owner': 'exercise serving on-call; data owner reviews distribution',
              'reference_count': len(reference), 'observed_input_count': len(valid),
              'reference_high_vibration_fraction': sum(
                  row['vibration'] >= 0.5 for row in reference) / len(reference),
              'observed_high_vibration_fraction': (
                  sum(event['vibration'] >= 0.5 for event in valid) / len(valid)
                  if valid else None),
              'labeled_outcomes': 0, 'realized_performance': None}
    result['input_distribution_review'] = (
        abs(result['observed_high_vibration_fraction'] -
            result['reference_high_vibration_fraction']) >= 0.25 if valid else None)
    result['outcome_review'] = 'Labels unavailable; distribution shift does not prove quality loss.'
    return result

def monitor():
    result = monitoring_report()
    write('evidence/07_monitor.json', result)
    print(json.dumps(result, indent=2))

def accept():
    decision = read('evidence/06_decision.json')
    passed = current_gate()
    require(decision['version'] == 'v2' and decision['actor'].strip()
            and decision['gate_sha256'] == digest('evidence/05_passed.json'),
            'Approval does not bind the current gate.')
    recovered = read('evidence/08_recovery.json')
    monitored = read('evidence/07_monitor.json')
    release = read('release.json')
    rejected = read('evidence/04_rejected.json')
    require(rejected['status'] == 'failed'
            and rejected['reason'] == 'Release digest mismatch.'
            and rejected['candidate_sha256'] == decision['artifact_sha256'],
            'Missing intentional digest rejection evidence.')
    require(passed['status'] == 'passed' and decision['gate_evidence'] ==
            'evidence/05_passed.json', 'Gate/decision link failed.')
    require(decision['artifact_sha256'] == manifest('v2')['artifact_sha256'],
            'Decision/candidate link failed.')
    require(release == {'version': 'v1',
                        'artifact_sha256': manifest('v1')['artifact_sha256']},
            'Recovered release does not match v1.')
    require(recovered['broken_release'] == {'health': 503, 'prediction': 503}
            and recovered['restored_artifact_sha256'] == release['artifact_sha256'],
            'Recovery evidence mismatch.')
    require(monitored == monitoring_report(),
            'Monitoring evidence stale or inconsistent; rerun monitor before acceptance.')
    require(recovered['previous_candidate_sha256'] == decision['artifact_sha256']
            and recovered['before'] == passed['service_checks']
            and recovered['restored'] == {'health': 200, 'prediction': 200,
                'invalid_input': 422, 'model_version': 'v1', 'prediction_value': 1,
                'artifact_sha256': release['artifact_sha256']}, 'Restoration checks missing.')
    require(monitored['labeled_outcomes'] == 0 and
            monitored['realized_performance'] is None, 'Monitoring claims unsupported outcomes.')
    live = with_server(lambda port: service_checks(port, 'v1'))
    monitor()
    result = {'status': 'passed', 'exercise': True,
              'evidence_sha256': {name: digest('evidence/' + name) for name in
                  ('04_rejected.json', '05_passed.json', '06_decision.json',
                   '07_monitor.json', '08_recovery.json')},
              'checks': ['artifact and training digests', 'gate and decision linkage',
                         'recovered release identity', 'monitoring limits',
                         'repeated health, prediction, and invalid-input requests'],
              'serving': live}
    write('evidence/09_acceptance.json', result)
    print(json.dumps(result, indent=2))

def probe(port):
    print(json.dumps({
        'health': call(port, '/health'),
        'valid': call(port, '/predict', {'vibration': 0.8, 'temperature': 72}),
        'invalid': call(port, '/predict', {'vibration': 0.8})
    }, indent=2))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['init', 'build', 'gate', 'approve',
                                            'serve', 'probe', 'exercise', 'monitor',
                                            'accept'])
    parser.add_argument('--bad-digest', action='store_true')
    parser.add_argument('--actor')
    parser.add_argument('--port', type=int, help='serve: default auto-select; probe: required')
    args = parser.parse_args()
    if args.action == 'init': init()
    elif args.action == 'build': build()
    elif args.action == 'gate': gate(args.bad_digest)
    elif args.action == 'approve': approve(args.actor or '')
    elif args.action == 'serve':
        server = HTTPServer(('127.0.0.1', args.port or 0), Handler)
        server.staged_selection = None
        print(f'Serving on 127.0.0.1:{server.server_port}; press Ctrl+C to stop.', flush=True)
        try: server.serve_forever()
        except KeyboardInterrupt: pass
        finally: server.server_close()
    elif args.action == 'probe':
        if not args.port or not 1 <= args.port <= 65535:
            parser.error('probe requires --port with the port printed by serve')
        probe(args.port)
    elif args.action == 'exercise': exercise()
    elif args.action == 'monitor': monitor()
    elif args.action == 'accept': accept()

if __name__ == '__main__':
    try:
        main()
    except (OSError, KeyError, ValueError, TypeError, OverflowError) as error:
        print('Check failed:', error, file=sys.stderr)
        raise SystemExit(1)
