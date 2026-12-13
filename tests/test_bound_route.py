"""Scoped new implementation tests. Do not run earlier course suites here."""
import importlib.util
import json
from pathlib import Path
import sys
import unittest

ROOT = next(Path(__file__).resolve().parents[1].glob('modules/06/lessons/30-*/bound-route'))


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT/f'{name}.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


bound = load('bound_route')
sys.modules['bound_route'] = bound
exercise = load('exercise')


class BoundRoute(unittest.TestCase):
    def setUp(self):
        self.source, self.ctx = exercise.inputs()
        self.package = {**self.source, 'gate.json': bound.gate(self.source, self.ctx)}
        self.review = exercise.review(self.package, self.ctx)

    def test_exact_bytes_consumed_without_mutation_or_authorization(self):
        before = dict(self.package)
        selected, receipt = bound.prepare_stage(self.package, self.ctx, self.review)
        self.assertEqual(dict(selected), before)
        self.package['model.bytes'] = b'late source substitution'
        self.assertEqual(selected['model.bytes'], before['model.bytes'])
        with self.assertRaises(TypeError):
            selected['model.bytes'] = b'cannot change the immutable selection'
        self.assertEqual(receipt['promotion'], 'HELD')
        self.assertFalse(receipt['authorization_verified'])

    def test_all_members_bound_to_review_even_if_gate_recomputed(self):
        for name in sorted(bound.MEMBERS):
            with self.subTest(member=name):
                source = dict(self.source)
                # Whitespace is semantically harmless but changes approved package bytes.
                source[name] += b'\n'
                try:
                    rebuilt = {**source, 'gate.json': bound.gate(source, self.ctx)}
                except bound.Held:
                    continue  # Strict identity rejects altered model or manifest earlier.
                with self.assertRaises(bound.Held):
                    bound.prepare_stage(rebuilt, self.ctx, self.review)

    def test_exact_numeric_boundary_missing_slice_and_nonfinite(self):
        self.assertTrue(json.loads(self.package['gate.json'])['passed'])
        for edit in (lambda r: r['slices'].pop('rural'),
                     lambda r: r.update(overall_accuracy=True),
                     lambda r: r.update(overall_accuracy=float('nan')),
                     lambda r: r.update(slices={'rural': 0.789999, 'urban': 0.85})):
            source = dict(self.source)
            record = json.loads(source['evaluation.json']);edit(record)
            source['evaluation.json'] = json.dumps(record).encode()
            with self.assertRaises(bound.Held): bound.gate(source, self.ctx)

    def test_context_and_package_inventory(self):
        for key, value in (('run_attempt', True), ('environment', 'production'), ('slices', [])):
            ctx = json.loads(self.ctx);ctx[key] = value
            with self.assertRaises(bound.Held): bound.gate(self.source, bound.encode(ctx))
        for mode in ('missing', 'extra'):
            package = dict(self.package)
            if mode == 'missing':package.pop('requirements.lock')
            else: package['decision.json'] = b'{}'
            with self.assertRaises(bound.Held):bound.prepare_stage(package, self.ctx, self.review)

    def test_all_required_review_context_fields_and_pending_rejected(self):
        for key in ('repository', 'workflow', 'commit', 'run_id', 'environment'):
            review = json.loads(self.review);review[key] = 'wrong-context'
            with self.assertRaisesRegex(bound.Held, 'review context mismatch'):
                bound.prepare_stage(self.package, self.ctx, bound.encode(review))
        review = json.loads(self.review);review['run_attempt'] = True
        with self.assertRaises(bound.Held):bound.prepare_stage(self.package, self.ctx, bound.encode(review))
        report, *_ = exercise.run()
        self.assertEqual(len(report), 14)
        self.assertTrue(all(r['result']=='REJECTED' for r in report[1:]))

    def test_json_duplicates_never_silently_replace_identity(self):
        source = dict(self.source)
        source['manifest.json'] = b'{"model_version":"old","model_version":"new"}'
        with self.assertRaisesRegex(bound.Held, 'duplicate field'):bound.gate(source, self.ctx)


if __name__ == '__main__':
    unittest.main()
