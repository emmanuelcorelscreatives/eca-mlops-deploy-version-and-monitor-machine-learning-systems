"""Only this new offline cluster. No old-suite, hosted sources, ports or packages."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]


def practice(n):
    return next(REPO.glob(f'modules/06/lessons/{n}-*/practice'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class HeldPromotion(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for n in (29, 30, 31):
            shutil.copytree(practice(n), self.root/str(n))

    def command(self, n, *args, expected=0):
        result = subprocess.run([sys.executable, '-B', *args], cwd=self.root/str(n),
                                capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, expected, result.stdout+result.stderr)
        self.assertNotIn('Traceback', result.stderr)
        return result.stdout

    def make(self, case='pass', name='example'):
        self.command(30, 'make_inputs.py', case, name)
        return self.root/'30'/name

    def review(self, root, mode='review', expected=0):
        return json.loads(self.command(30, 'offline_review.py', mode, str(root), expected=expected))

    def edit(self, path, update):
        value = json.loads(path.read_text())
        update(value)
        path.write_text(json.dumps(value, indent=2)+'\n')

    def test_l29_exact_supplied_negative_decision_and_link(self):
        root = self.root/'29'
        packet = (root/'review-packet.md').read_text()
        record = (root/'decision-churn-v12.md').read_text()
        for text in ('churn-v12', 'candidate/churn-v12', 'Maya Chen', 'staging'):
            self.assertIn(text, packet)
            self.assertIn(text, record)
        self.assertIn('NOT APPROVED for staging', record)
        self.assertIn('risk sign-off is pending', record)
        self.assertIn('(review-packet.md)', record)
        self.assertIn('Practice case only', packet)

    def test_l30_technical_pass_and_exact_two_point_floor_still_held(self):
        root = self.make()
        inputs = {str(p.relative_to(root)): sha(p) for p in root.rglob('*') if p.is_file()}
        checked, reviewed = self.review(root, 'check'), self.review(root)
        self.assertEqual(checked['accuracy']['rural']['floor'], '0.79')
        self.assertTrue(checked['accuracy']['rural']['passed'])
        for result in (checked, reviewed):
            self.assertEqual(result['promotion'], 'HELD')
            self.assertEqual(result['authorization'], 'NOT EVALUATED OFFLINE')
            self.assertEqual(result['hosted_ci'], 'NOT RUN')
        self.assertEqual(inputs, {str(p.relative_to(root)): sha(p) for p in root.rglob('*') if p.is_file()})
        self.assertFalse((root/'staging-package').exists())
        self.assertFalse((root/'decision.json').exists())

    def test_l30_slice_failure_no_checked_copy(self):
        root = self.make('slice-fail')
        result = self.review(root, 'check', expected=1)
        self.assertEqual(result['failed_checks'], ['rural'])
        self.assertTrue(result['accuracy']['overall']['passed'])
        self.assertFalse((root/'candidate-checked').exists())

    def test_l30_each_transferred_member_is_bound(self):
        root = self.make()
        bundle = root/'candidate-checked'
        for p in sorted(bundle.iterdir()):
            original = p.read_bytes()
            with self.subTest(member=p.name):
                if p.name == 'gate.json':
                    self.edit(p, lambda d: d.update(candidate_version='another-model'))
                else:
                    p.write_bytes(original+b'\n')
                result = self.review(root, expected=2)
                self.assertEqual(result['promotion'], 'HELD')
                p.write_bytes(original)
        self.review(root)

    def test_l30_same_name_foreign_case_or_missing_member_rejected(self):
        root = self.make(name='one')
        two = self.make(name='two')
        self.edit(two/'context.json', lambda d: d.update(revision='another-revision'))
        shutil.copyfile(two/'context.json', root/'candidate-checked/context.json')
        self.review(root, expected=2)
        extra = two/'candidate-checked/unexpected.txt'
        extra.write_text('unreviewed')
        self.assertIn('member set', self.review(two, expected=2)['input_error'])

    def test_l30_schema_identity_and_shared_evaluation_gaps(self):
        for index, (file, mutate) in enumerate([
            ('candidate/input.json', lambda d: d.update(ordered_features=['stops', 'distance_km'])),
            ('candidate/manifest.json', lambda d: d.update(model_version='wrong-version')),
            ('baseline/manifest.json', lambda d: d.update(evaluation_sha256='0'*64)),
            ('context.json', lambda d: d.update(evaluation_set='other-set')),
        ]):
            root = self.make(name=f'case{index}')
            self.edit(root/file, mutate)
            self.review(root, 'check', expected=2)
        root = self.make(name='changedbytes')
        (root/'candidate/model.bytes').write_text('changed')
        self.assertIn('model digest', self.review(root, 'check', expected=2)['input_error'])

    def test_l30_invalid_numbers_and_named_slices(self):
        for index, value in enumerate([True, '0.82', -0.1, 1.1, float('nan'), float('inf')]):
            root = self.make(name=f'numeric{index}')
            p = root/'candidate/evaluation.json'
            self.edit(p, lambda d: d.update(overall_accuracy=value))
            self.edit(root/'candidate/manifest.json', lambda d: d.update(evaluation_sha256=sha(p)))
            self.review(root, 'check', expected=2)
        root = self.make(name='missing-slice')
        p = root/'candidate/evaluation.json'
        self.edit(p, lambda d: d['slices'].pop('rural'))
        self.edit(root/'candidate/manifest.json', lambda d: d.update(evaluation_sha256=sha(p)))
        self.assertIn('slice names', self.review(root, 'check', expected=2)['input_error'])

    def test_l31_two_source_rejections_and_retained_negatives(self):
        root = self.root/'31'
        pointer = root/'staging/current.json'
        original = pointer.read_bytes()
        quality = json.loads(self.command(31, 'check_gate.py', 'quality', expected=1))
        evidence = (root/'evidence/quality.json').read_bytes()
        compatibility = json.loads(self.command(31, 'check_gate.py', 'compatibility', expected=1))
        self.assertEqual(quality['failed_checks'], ['slice_accuracy'])
        self.assertEqual(compatibility['failed_checks'], ['features'])
        self.assertNotEqual(quality['candidate_sha256'], compatibility['candidate_sha256'])
        self.assertEqual(quality['policy_sha256'], compatibility['policy_sha256'])
        for report in (quality, compatibility):
            self.assertEqual(report['pointer_before_sha256'], report['pointer_after_sha256'])
            self.assertEqual(report['hosted_jobs'], 'NOT RUN')
            self.assertEqual(report['promotion'], 'HELD')
        self.command(31, 'check_gate.py', 'quality', expected=2)
        self.assertEqual((root/'evidence/quality.json').read_bytes(), evidence)
        self.assertEqual(pointer.read_bytes(), original)

    def test_l31_invalid_policy_setup_is_not_a_gate_rejection(self):
        root = self.root/'31'
        self.edit(root/'gate_policy.json', lambda d: d.update(min_slice_accuracy=0.0))
        result = json.loads(self.command(31, 'check_gate.py', 'quality', expected=2))
        self.assertIn('supplied challenge policy', result['input_error'])
        self.assertFalse((root/'evidence/quality.json').exists())

    def test_l31_invalid_scores_never_accept(self):
        root = self.root/'31'
        original = (root/'candidate-quality.json').read_bytes()
        for value in (True, '0.82', -1, 2, float('nan'), float('inf')):
            (root/'candidate-quality.json').write_bytes(original)
            self.edit(root/'candidate-quality.json', lambda d: d.update(accuracy=value))
            self.command(31, 'check_gate.py', 'quality', expected=2)
        self.assertFalse((root/'evidence/quality.json').exists())


if __name__ == '__main__':
    unittest.main()
