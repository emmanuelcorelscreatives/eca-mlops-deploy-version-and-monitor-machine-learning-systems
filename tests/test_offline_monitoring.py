"""Source-aligned standalone gate and monitoring checks: no ports or dependencies."""
import csv
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]


class OfflineMonitoring(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def copy(self, number):
        destination = self.root / str(number)
        shutil.copytree(next(REPO.glob(f'modules/*/lessons/{number:02d}-*/practice')), destination)
        return destination

    def run_script(self, root, script, *args, expected=0):
        result = subprocess.run([sys.executable, '-I', '-B', script, *args], cwd=root,
                                capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        self.assertNotIn('Traceback', result.stderr)
        return result.stdout + result.stderr

    def write(self, root, name, value):
        (root / name).write_text(json.dumps(value) + '\n')

    def edit_csv(self, root, name, change):
        path = root / name
        reader = csv.DictReader(io.StringIO(path.read_text()))
        fields, rows = reader.fieldnames, list(reader)
        change(rows)
        with path.open('w', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)

    def gate(self, root, candidate, expected=0):
        return self.run_script(root, 'eval_gate.py', 'gate_policy.json', 'baseline.json', candidate, expected=expected)

    def test_gate_source_positive_and_negative_results(self):
        root = self.copy(27)
        self.run_script(root, 'make_demo_data.py')
        self.assertIn('overall: baseline=1.5000 candidate=1.4500 limit=1.5200 PASS', self.gate(root, 'candidate-pass.json'))
        failed = self.gate(root, 'candidate-fail.json', expected=1)
        self.assertIn('overall: baseline=1.5000 candidate=1.1000 limit=1.5200 PASS', failed)
        self.assertIn('rural: baseline=2.0000 candidate=2.2000 limit=2.0500 FAIL', failed)
        self.assertIn('too few cases in rural: 19', self.gate(root, 'candidate-missing.json', expected=2))
        self.assertIn('actual differs', self.gate(root, 'candidate-incompatible.json', expected=2))

    def test_gate_bad_policy_fails_closed(self):
        root = self.copy(27)
        self.run_script(root, 'make_demo_data.py')
        original = json.loads((root/'gate_policy.json').read_text())
        for field, value in [('slices', []), ('slices', ['rural', 'rural']),
                             ('slices', [False]), ('min_rows_per_slice', True),
                             ('min_rows_per_slice', 0), ('max_slice_regression', -1),
                             ('max_slice_regression', float('nan')),
                             ('max_overall_regression', float('inf')),
                             ('max_overall_regression', True), ('eval_set', '')]:
            with self.subTest(field=field, value=value):
                self.write(root, 'gate_policy.json', {**original, field: value})
                output = self.gate(root, 'candidate-pass.json', expected=2)
                self.assertNotIn('GATE PASS', output)
        self.write(root, 'gate_policy.json', [])
        self.gate(root, 'candidate-pass.json', expected=2)

    def test_gate_corrupt_pairs_and_overflow(self):
        root = self.copy(27)
        self.run_script(root, 'make_demo_data.py')
        source = json.loads((root/'candidate-pass.json').read_text())
        for field, value in [('actual', True), ('prediction', '11'),
                             ('prediction', float('nan')), ('slice', []), ('id', '')]:
            candidate = json.loads(json.dumps(source))
            candidate['rows'][0][field] = value
            self.write(root, 'bad.json', candidate)
            self.gate(root, 'bad.json', expected=2)
        duplicate = json.loads(json.dumps(source))
        duplicate['rows'].append(duplicate['rows'][0])
        self.write(root, 'bad.json', duplicate)
        self.assertIn('duplicate case identifier', self.gate(root, 'bad.json', expected=2))
        for row in source['rows']:
            row['actual'], row['prediction'] = 1e308, -1e308
        self.write(root, 'baseline.json', source)
        self.write(root, 'bad.json', source)
        output = self.gate(root, 'bad.json', expected=2)
        self.assertIn('metric overflow', output)
        self.assertNotIn('overall:', output)

    def test_drift_distributions_not_performance(self):
        root = self.copy(33)
        normal = self.run_script(root, 'input_drift_demo.py', 'normal')
        shifted = self.run_script(root, 'input_drift_demo.py', 'shifted')
        self.assertIn('45 plus: 0% -> 0% (+0 pp)', normal)
        self.assertIn('web: 60% -> 55% (-5 pp)', normal)
        self.assertIn('45 plus: 0% -> 80% (+80 pp)', shifted)
        self.assertIn('web: 60% -> 20% (-40 pp)', shifted)
        self.run_script(root, 'input_drift_demo.py', 'unknown', expected=1)

    def test_outcomes_cutoffs_no_future_label_leakage(self):
        root = self.copy(34)
        early = self.run_script(root, 'outcome_monitor.py', '--as-of', '2026-10-20')
        later = self.run_script(root, 'outcome_monitor.py', '--as-of', '2026-10-24')
        self.assertIn('Oct 01-05: eligible=5 labeled=4 missing=1 coverage=4/5 (80.0%) accuracy=3/4 (75.0%)', early)
        self.assertIn('Oct 08-12: eligible=5 labeled=2 missing=3 coverage=2/5 (40.0%) accuracy=1/2 (50.0%)', early)
        self.assertIn('Oct 08-12: eligible=5 labeled=3 missing=2 coverage=3/5 (60.0%) accuracy=2/3 (66.7%)', later)
        self.assertIn('eligible=0 labeled=0 missing=0 coverage=n/a accuracy=n/a', self.run_script(root, 'outcome_monitor.py', '--as-of', '2026-10-01'))
        self.run_script(root, 'outcome_monitor.py', '--as-of', 'not-a-date', expected=1)

    def test_outcome_join_errors(self):
        root = self.copy(34)
        original = (root/'outcomes.csv').read_bytes()
        changes = [lambda rows: rows.append(dict(rows[0])),
                   lambda rows: rows[0].update(request_id='missing'),
                   lambda rows: rows[0].update(actual_label='2'),
                   lambda rows: rows[0].update(label_available_at='2026-09-30')]
        for change in changes:
            (root/'outcomes.csv').write_bytes(original)
            self.edit_csv(root, 'outcomes.csv', change)
            output = self.run_script(root, 'outcome_monitor.py', '--as-of', '2026-10-20', expected=1)
            self.assertIn('Invalid outcome input:', output)
            self.assertNotIn('eligible=', output)

    def test_aggregate_review_reference_results(self):
        root = self.copy(46)
        output = self.run_script(root, 'review.py')
        for text in ('server_error_pct=0.5', 'server_error_pct=3.0', 'missing_income_pct=8.0',
                     'partner_channel_pct=40.0', 'label_coverage_pct=10.0',
                     'matched_accuracy_pct=75.0 unmatched=864'):
            self.assertIn(text, output)
        self.edit_csv(root, 'outcomes.csv', lambda rows: rows[1].update(matched_labels='0', correct='0'))
        output = self.run_script(root, 'review.py')
        self.assertIn('label_coverage_pct=0.0 matched_accuracy_pct=n/a unmatched=960', output)

    def test_aggregate_review_rejects_duplicate_and_impossible_counts(self):
        root = self.copy(46)
        originals = {name: (root/name).read_bytes() for name in ('service.csv','inputs.csv','outcomes.csv')}
        cases = [('service.csv', lambda r: r.append(dict(r[1]))),
                 ('service.csv', lambda r: r[1].update(server_errors='1201')),
                 ('service.csv', lambda r: r[1].update(cpu_peak_pct='NaN')),
                 ('inputs.csv', lambda r: r[1].update(missing_income='-1')),
                 ('inputs.csv', lambda r: r[1].update(partner_channel='1201')),
                 ('outcomes.csv', lambda r: r[1].update(correct='97')),
                 ('outcomes.csv', lambda r: r[1].update(matched_labels='961'))]
        for name, change in cases:
            for file, body in originals.items(): (root/file).write_bytes(body)
            self.edit_csv(root, name, change)
            output = self.run_script(root, 'review.py', expected=1)
            self.assertIn('Invalid review input:', output)
            self.assertNotIn('before service:', output)


if __name__ == '__main__':
    unittest.main()
