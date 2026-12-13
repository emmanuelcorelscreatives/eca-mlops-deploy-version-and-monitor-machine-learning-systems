"""Read-only review of inert teaching fixtures, not a workflow runner."""
import argparse
from decimal import Decimal
import hashlib
import json
from pathlib import Path

FILES = {
    'model.bytes': 'candidate/model.bytes',
    'manifest.json': 'candidate/manifest.json',
    'input.json': 'candidate/input.json',
    'evaluation.json': 'candidate/evaluation.json',
    'requirements.lock': 'candidate/requirements.lock',
    'baseline-manifest.json': 'baseline/manifest.json',
    'baseline-evaluation.json': 'baseline/evaluation.json',
    'contract.json': 'contracts/input.json',
    'context.json': 'context.json',
}
RUN_KIND = 'offline-teaching-fixture'
SLICES = {'urban', 'rural'}


def require(test, message):
    if not test:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f'duplicate JSON key: {key}')
        result[key] = value
    return result


def invalid_constant(token):
    raise ValueError(f'nonfinite JSON number: {token}')


def obj(raw):
    value = json.loads(raw.decode('utf-8'), parse_float=Decimal,
                       parse_constant=invalid_constant, object_pairs_hook=unique)
    require(isinstance(value, dict), 'expected JSON object')
    return value


def score(value):
    require(type(value) in (int, Decimal) and 0 <= value <= 1,
            'accuracy must be a number between 0 and 1')
    return Decimal(value)


def comparison(files):
    context = obj(files['context.json'])
    require(set(context) == {'kind', 'case_id', 'revision', 'evaluation_set', 'required_slices'}
            and context['kind'] == RUN_KIND, 'not an offline teaching context')
    for field in ('case_id', 'revision', 'evaluation_set'):
        require(isinstance(context[field], str) and context[field].strip(), f'missing {field}')
    require(context['required_slices'] == sorted(SLICES), 'required slice policy differs')
    candidate, baseline = (obj(files[name]) for name in ('manifest.json', 'baseline-manifest.json'))
    for manifest, name in ((candidate, 'evaluation.json'), (baseline, 'baseline-evaluation.json')):
        for field in ('model_version', 'dataset_id', 'code_id'):
            require(isinstance(manifest.get(field), str) and manifest[field].strip(), f'missing {field}')
        require(manifest.get('evaluation_sha256') == digest(files[name]), f'{name} digest differs from manifest')
    require(candidate['model_version'] != baseline['model_version'], 'candidate and baseline must differ')
    require(candidate.get('model_sha256') == digest(files['model.bytes']), 'candidate model digest mismatch')
    contract, request = (obj(files[name]) for name in ('contract.json', 'input.json'))
    require(contract == {'schema': 'eta-v1', 'ordered_features': ['distance_km', 'stops']}
            and request == contract, 'candidate schema or contract differs')
    require(files['requirements.lock'] == b'# Offline fixture: standard library only.\n',
            'unexpected requirements lock')
    ce, be = (obj(files[name]) for name in ('evaluation.json', 'baseline-evaluation.json'))
    for report, manifest in ((ce, candidate), (be, baseline)):
        require(report.get('model_version') == manifest['model_version'], 'evaluation model version differs')
        require(report.get('evaluation_set') == context['evaluation_set'], 'evaluation set differs')
        require(isinstance(report.get('slices'), dict) and report['slices'].keys() == SLICES,
                'required slice names differ or are missing')
    scores = {}
    failures = []
    for name in ('overall', *sorted(SLICES)):
        c, b = ((score(report.get('overall_accuracy')) if name == 'overall' else score(report['slices'][name]))
                for report in (ce, be))
        floor = b if name == 'overall' else b - Decimal('0.02')
        passed = c >= floor
        scores[name] = {'candidate': str(c), 'baseline': str(b), 'floor': str(floor), 'passed': passed}
        if not passed:
            failures.append(name)
    return {
        'context': context, 'candidate_version': candidate['model_version'],
        'baseline_version': baseline['model_version'], 'passed': not failures,
        'failed_checks': failures, 'accuracy': scores,
        'input_sha256': {name: digest(raw) for name, raw in files.items()},
    }


def read_files(root, layout):
    return {name: (root / path).read_bytes() for name, path in layout.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('check', 'review'))
    parser.add_argument('workspace', type=Path)
    args = parser.parse_args()
    try:
        expected = comparison(read_files(args.workspace, FILES))
        if args.mode == 'review':
            bundle = args.workspace / 'candidate-checked'
            require({path.name for path in bundle.iterdir()} == FILES.keys() | {'gate.json'},
                    'checked package member set differs')
            transferred = read_files(bundle, {name: name for name in FILES})
            require(expected['input_sha256'] == {name: digest(raw) for name, raw in transferred.items()},
                    'checked package does not match expected input bytes')
            require(obj((bundle/'gate.json').read_bytes()) == expected,
                    'gate evidence does not match recomputed context, identity or result')
        result = {**expected, 'mode': args.mode, 'promotion': 'HELD',
                  'authorization': 'NOT EVALUATED OFFLINE', 'hosted_ci': 'NOT RUN'}
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0 if expected['passed'] else 1
    except (OSError, ValueError, TypeError, ArithmeticError) as error:
        print(json.dumps({'passed': False, 'promotion': 'HELD', 'input_error': str(error)}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
