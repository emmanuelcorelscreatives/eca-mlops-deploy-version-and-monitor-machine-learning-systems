"""New file-only handoff exercise. All context/review identities are labeled test data."""
from copy import deepcopy
import json
from pathlib import Path
import sys

from bound_route import Held, digest, encode, fingerprint, gate, prepare_stage


def inputs():
    context = {'repository': 'teaching-only/mlops', 'workflow': 'teaching-workflow',
               'commit': 'a' * 40, 'run_id': 'test-data-not-a-hosted-run', 'run_attempt': 1,
               'environment': 'staging', 'evaluation_set_sha256': digest(b'teaching evaluation set'),
               'slices': ['rural', 'urban'], 'triggering_actor': 'test-trigger'}
    result = {'model.bytes': b'Inert example model bytes; never deserialize.\n',
              'requirements.lock': b'# No dependencies for this test.\n',
              'input.json': encode({'schema': 'example-v1', 'ordered_features': ['age', 'balance']}),
              'contract.json': encode({'schema': 'example-v1', 'ordered_features': ['age', 'balance']})}
    for prefix, version in (('', 'candidate-31'), ('baseline-', 'baseline-30')):
        model_sha = digest(result['model.bytes']) if not prefix else digest(b'baseline not moved')
        manifest = {'model_version': version, 'model_sha256': model_sha,
                    'dataset_id': 'test-data-training', 'code_id': 'test-data-source'}
        result[prefix+'manifest.json'] = encode(manifest)
        result[prefix+'evaluation.json'] = encode({
            'model_version': version, 'model_sha256': model_sha,
            'manifest_sha256': digest(result[prefix+'manifest.json']),
            'evaluation_set_sha256': context['evaluation_set_sha256'],
            'overall_accuracy': 0.82 if not prefix else 0.81,
            'slices': {'rural': 0.79 if not prefix else 0.81, 'urban': 0.85 if not prefix else 0.81}})
    return result, encode(context)


def review(package, context_raw):
    ctx = json.loads(context_raw)
    value = {key: ctx[key] for key in ('repository', 'workflow', 'commit', 'run_id', 'run_attempt', 'environment')}
    return encode({**value, 'state': 'approved', 'reviewer': 'test-reviewer-not-a-real-person',
                   'rationale': 'Teaching data only; not authorization.', 'package_sha256': fingerprint(package)})


def run():
    source, ctx = inputs()
    package = {**source, 'gate.json': gate(source, ctx)}
    review_raw = review(package, ctx)
    selected, receipt = prepare_stage(package, ctx, review_raw)
    assert dict(selected) == package and receipt['promotion'] == 'HELD'
    # Pure functions never receive authority to mutate a pointer or transport bytes.
    baseline = encode({'candidate_id': 'baseline-30'})
    cases = []
    for name, alter in (
        ('quality', lambda value: value.update(slices={'rural': 0.78, 'urban': 0.85})),
        ('wrong-model', lambda value: value.update(model_version='different-version')),
        ('wrong-eval-set', lambda value: value.update(evaluation_set_sha256='0'*64)),
    ):
        modified = deepcopy(package)
        value = json.loads(modified['evaluation.json'])
        alter(value)
        modified['evaluation.json'] = encode(value)
        cases.append((name, modified, ctx, review_raw))
    modified = dict(package)
    modified['input.json'] = encode({'schema': 'example-v1', 'ordered_features': ['balance', 'age']})
    cases.append(('compatibility', modified, ctx, review_raw))
    for name, file in (('changed-lock', 'requirements.lock'), ('changed-model', 'model.bytes')):
        modified = dict(package); modified[file] += b'changed'
        cases.append((name, modified, ctx, review_raw))
    for key, value in (('run_id', 'another-run'), ('run_attempt', 2), ('commit', 'b'*40),
                       ('state', 'pending'), ('reviewer', 'test-trigger'), ('rationale', ''),
                       ('package_sha256', '0'*64)):
        modified = json.loads(review_raw);modified[key] = value
        cases.append(('review-'+key, package, ctx, encode(modified)))
    reports = [{'case': 'matching-test-data', **receipt}]
    for name, candidate, context, decision in cases:
        try:
            prepare_stage(candidate, context, decision)
        except Held as error:
            reports.append({'case': name, 'result': 'REJECTED', 'reason': str(error),
                            'promotion': 'HELD', 'baseline_sha256': digest(baseline)})
        else:
            raise AssertionError(f'Unexpected acceptance: {name}')
    assert baseline == encode({'candidate_id': 'baseline-30'})
    return reports, package, ctx, review_raw, baseline


if __name__ == '__main__':
    # Materialize fixtures only when explicitly given a NEW exercise directory.
    reports, package, context, review_raw, baseline = run()
    if len(sys.argv) != 2:
        raise SystemExit('usage: python exercise.py NEW_DIRECTORY')
    root = Path(sys.argv[1]);root.mkdir()
    (root/'checked').mkdir(); (root/'inputs').mkdir()
    for name, raw in package.items():
        (root/'checked'/name).write_bytes(raw)
        if name != 'gate.json': (root/'inputs'/name).write_bytes(raw)
    for name, raw in (('context.json', context), ('review-test-data.json', review_raw),
                      ('baseline.json', baseline), ('expected-results.json', encode(reports))):
        (root/name).write_bytes(raw)
    command_pins = {'context_sha256': digest(context), 'review_sha256': digest(review_raw)}
    print(json.dumps({'cases': len(reports), 'rejections': len(reports)-1, 'pins': command_pins,
                      'promotion': 'HELD', 'hosted': 'NOT RUN'}, indent=2))
