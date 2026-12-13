"""Bounded stdlib checks; all generated state stays in disposable workspaces."""
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from urllib.request import ProxyHandler, Request, build_opener
import unittest

REPO = Path(__file__).resolve().parents[1]

def practice(number):
    return next(REPO.glob(f'modules/*/lessons/{number:02d}-*/practice'))

class Fixtures(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def run_script(self, directory, script, *args, expected=0):
        result = subprocess.run([sys.executable, '-B', script, *args], cwd=directory,
                                capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def copy(self, number):
        dest = self.root / str(number)
        shutil.copytree(practice(number), dest)
        return dest

    def capstone(self):
        root = self.copy(48)
        self.run_script(root, 'capstone.py', 'init')
        self.run_script(root, 'capstone.py', 'build')
        return root

    def gate_approve(self, root):
        self.run_script(root, 'capstone.py', 'gate', '--bad-digest', expected=1)
        self.run_script(root, 'capstone.py', 'gate')
        passed = json.loads((root/'evidence/05_passed.json').read_text())
        self.assertEqual(passed['service_checks']['model_version'], 'v2')
        self.assertEqual(passed['heldout_accuracy'], {'v1': 1.0, 'v2': 1.0})
        self.run_script(root, 'capstone.py', 'approve', '--actor', 'local-test-reviewer')

    def test_versioning_rebuild_and_changed_input_rejection(self):
        root = self.copy(18)
        self.run_script(root, 'workflow.py', 'baseline')
        original = (root/'manifest.json').read_bytes()
        self.run_script(root, 'workflow.py', 'rebuild')
        result = json.loads((root/'verification.json').read_text())
        self.assertEqual(result['status'], 'match')
        self.assertEqual(result['observed']['probe_prediction'], '11/1')
        self.run_script(root, 'workflow.py', 'baseline', expected=1)
        snapshot = root/'data/snapshot.csv'
        saved = snapshot.read_bytes()
        snapshot.write_bytes(saved.replace(b'4,9', b'4,10'))
        self.assertIn('recorded file changed: data', self.run_script(root, 'workflow.py', 'rebuild', expected=1))
        self.assertEqual((root/'manifest.json').read_bytes(), original)
        snapshot.write_bytes(saved)
        self.run_script(root, 'workflow.py', 'rebuild')

    def test_full_release_monitor_and_recovery(self):
        root = self.capstone()
        self.gate_approve(root)
        rejected = (root/'evidence/04_rejected.json').read_bytes()
        self.run_script(root, 'capstone.py', 'exercise')
        self.run_script(root, 'capstone.py', 'monitor')
        report = json.loads((root/'evidence/07_monitor.json').read_text())
        self.assertEqual(report['unavailable_requests'], 1)
        self.assertEqual(report['accepted_requests'], 3)
        self.assertEqual(report['rejected_requests'], 3)
        monitored = root/'evidence/07_monitor.json'
        original_monitor = monitored.read_bytes()
        report['accepted_requests'] = 999
        monitored.write_text(json.dumps(report))
        self.assertIn('Monitoring evidence stale or inconsistent',
                      self.run_script(root, 'capstone.py', 'accept', expected=1))
        monitored.write_bytes(original_monitor)
        self.assertEqual(report['labeled_outcomes'], 0)
        self.assertIsNone(report['realized_performance'])
        self.assertTrue(report['input_distribution_review'])
        self.run_script(root, 'capstone.py', 'accept')
        self.run_script(root, 'capstone.py', 'accept')
        result = json.loads((root/'evidence/09_acceptance.json').read_text())
        self.assertEqual(result['serving']['model_version'], 'v1')
        self.assertEqual(rejected, (root/'evidence/04_rejected.json').read_bytes())
        self.run_script(root, 'capstone.py', 'build', expected=1)
        self.run_script(root, 'capstone.py', 'gate', expected=1)
        self.run_script(root, 'capstone.py', 'exercise', expected=1)

    def test_stale_holdout_blocks_approval(self):
        root = self.capstone()
        self.run_script(root, 'capstone.py', 'gate')
        with (root/'snapshots/holdout.csv').open('a') as f:
            f.write('0.2,28,0\n')
        self.assertIn('Stale or mismatched gate', self.run_script(root, 'capstone.py', 'approve', '--actor', 'reviewer', expected=1))
        self.assertFalse((root/'evidence/06_decision.json').exists())

    def test_stale_decision_blocks_recovery(self):
        root = self.capstone()
        self.gate_approve(root)
        p = root/'evidence/05_passed.json'
        p.write_text(p.read_text()+'\n')
        self.assertIn('Decision gate changed', self.run_script(root, 'capstone.py', 'exercise', expected=1))

    def test_tampering_and_contract_boundaries(self):
        root = self.capstone()
        spec = importlib.util.spec_from_file_location('capstone', root/'capstone.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        for payload in ({}, [], {'vibration': True, 'temperature': 50},
                        {'vibration': float('nan'), 'temperature': 50},
                        {'vibration': 0.5, 'temperature': float('inf')},
                        {'vibration': 0.5, 'temperature': 101},
                        {'vibration': 0.5, 'temperature': 50, 'extra': 1}):
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                module.validate(payload)
        for payload in ({'vibration': 0, 'temperature': 0}, {'vibration': 1, 'temperature': 100}):
            self.assertEqual(module.validate(payload), payload)
        with self.assertRaises(ValueError):
            module.path('../outside')
        module.checked('v2')
        p = root/'contract.json'
        old = p.read_bytes()
        p.write_bytes(old+b'\n')
        with self.assertRaisesRegex(ValueError, 'Contract digest'):
            module.checked('v2')
        p.write_bytes(old)
        p = root/'artifacts/v2.json'
        p.write_text('{}')
        with self.assertRaisesRegex(ValueError, 'Artifact digest'):
            module.checked('v2')
        self.assertEqual(module.with_server(lambda port: module.call(port, '/health'))[0], 200) # v1 remains usable
        module.write('release.json', {'version': 'v2', 'artifact_sha256': module.manifest('v2')['artifact_sha256']})
        self.assertEqual(module.with_server(lambda port: module.call(port, '/predict', {'vibration': 0.8, 'temperature': 72}))[0], 503)

    def test_routing_retains_old_trace(self):
        root = self.copy(38)
        client = build_opener(ProxyHandler({}))
        observed = []
        for version in (1, 2):
            child = subprocess.Popen([sys.executable, '-B', 'service.py',
                                      f'artifacts/model-v{version}.json'], cwd=root,
                                     stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            try:
                # A bounded startup read, not a spin on a shared port.
                import selectors
                with selectors.DefaultSelector() as selector:
                    selector.register(child.stdout, selectors.EVENT_READ)
                    self.assertTrue(selector.select(timeout=5), 'routing service did not start')
                    banner = child.stdout.readline()
                    self.assertEqual(json.loads(banner)['loaded_version'], str(version))
                    # Text buffering can already hold the port line.
                    port = json.loads(child.stdout.readline())['port']
                request = Request(f'http://127.0.0.1:{port}/predict',
                                  data=(root/'request.json').read_bytes(),
                                  headers={'Content-Type': 'application/json'})
                with client.open(request, timeout=3) as response:
                    body = json.load(response)
                self.assertEqual(body['prediction'], 4 * (version + 1) + 1)
                self.assertEqual(body['artifact_version'], str(version))
                observed.append(body)
                (root/f'response-v{version}.json').write_text(json.dumps(body))
            finally:
                child.terminate()
                try:
                    child.communicate(timeout=3)
                except subprocess.TimeoutExpired:
                    child.kill()
                    child.communicate()
        for version, response in enumerate(observed, 1):
            record = json.loads(self.run_script(root, 'trace_lookup.py', f'response-v{version}.json'))
            self.assertEqual(record['artifact_sha256'], response['artifact_sha256'])
        self.assertNotEqual(observed[0]['artifact_sha256'], observed[1]['artifact_sha256'])

    def test_configuration_only_rollback_correction(self):
        root = self.copy(43)
        self.run_script(root, 'rollback_lab.py', 'prepare')
        self.run_script(root, 'rollback_lab.py', 'check', 'failed', expected=2)
        evidence = root/'rollback_lab/evidence'
        failed = (evidence/'failed.json').read_bytes()
        self.assertEqual(json.loads(failed)['actual']['health']['status'], 503)
        self.run_script(root, 'rollback_lab.py', 'repair')
        self.run_script(root, 'rollback_lab.py', 'check', 'restored')
        self.assertTrue(json.loads(self.run_script(root, 'rollback_lab.py', 'report'))['complete'])
        self.assertEqual((evidence/'failed.json').read_bytes(), failed)
        self.assertEqual(json.loads((evidence/'restored.json').read_text())['actual']['prediction']['body']['score'], 0.75)

    def test_monitoring_normal_shifted_and_review(self):
        root = self.copy(36)
        normal = self.run_script(root, 'monitor.py', 'normal')
        shifted = self.run_script(root, 'monitor.py', 'shifted')
        self.assertIn('Distribution threshold status: CLEAR', normal)
        self.assertIn('Distribution threshold status: REVIEW', shifted)
        self.assertIn('42.9%', shifted)
        root = self.copy(37)
        review = self.run_script(root, 'review_check.py')
        for text in ('Usable predictions: 8', 'Invalid requests: 2', '37.5%', '66.7%'):
            self.assertIn(text, review)
        (root/'labels.csv').write_text('request_id,actual\n101,1\n101,1\n')
        self.assertIn('duplicate request ID', self.run_script(root, 'review_check.py', expected=1))
        (root/'labels.csv').write_text('request_id,actual\n')
        self.assertIn('(n/a)', self.run_script(root, 'review_check.py'))

if __name__ == '__main__':
    unittest.main()
