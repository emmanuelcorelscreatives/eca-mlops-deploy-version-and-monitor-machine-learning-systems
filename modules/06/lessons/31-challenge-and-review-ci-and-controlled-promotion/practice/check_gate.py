"""Evaluate the two saved challenge revisions; never write a staging pointer."""
import argparse
from decimal import Decimal
import hashlib
import json
from pathlib import Path


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def score(value):
    require(type(value) is int or (type(value) is Decimal and value.is_finite()), 'accuracy must be a finite number in [0, 1]')
    require(0 <= value <= 1, 'accuracy must be a finite number in [0, 1]')
    return Decimal(value)


def decode(raw):
    def pairs(items):
        out = {}
        for key, value in items:
            require(key not in out, f'duplicate JSON key: {key}')
            out[key] = value
        return out

    def invalid(token):
        raise ValueError(f'invalid JSON constant: {token}')

    value = json.loads(raw.decode('utf-8'), parse_float=Decimal, parse_constant=invalid,
                       object_pairs_hook=pairs)
    require(isinstance(value, dict), 'expected JSON object')
    return value


def check(root, case):
    candidate_bytes = (root/f'candidate-{case}.json').read_bytes()
    policy_bytes = (root/'gate_policy.json').read_bytes()
    pointer = root/'staging/current.json'
    before = pointer.read_bytes()
    require(decode(before) == {'candidate_id': 'baseline-30'}, 'expected baseline-30 starting pointer')
    candidate = decode(candidate_bytes)
    policy = decode(policy_bytes)
    require(set(policy) == {'min_accuracy', 'min_slice_accuracy', 'required_features'} and
            score(policy['min_accuracy']) == Decimal('0.80') and
            score(policy['min_slice_accuracy']) == Decimal('0.75') and
            policy['required_features'] == ['age', 'balance'], 'expected the supplied challenge policy')
    require(set(candidate) == {'id', 'accuracy', 'slice_accuracy', 'features'} and candidate['id'] == 'candidate-31',
            'invalid candidate record')
    values = {field: score(candidate[field]) for field in ('accuracy', 'slice_accuracy')}
    features = candidate['features']
    require(isinstance(features, list) and all(isinstance(name, str) for name in features),
            'invalid positional feature list')
    failures = [field for field in values if values[field] < score(policy['min_'+field])]
    if features != policy['required_features']:
        failures.append('features')
    after = pointer.read_bytes()
    require(before == after, 'local pointer changed during check; stop and investigate')
    result = {
        'case': case, 'candidate_id': candidate['id'], 'candidate_sha256': sha(candidate_bytes),
        'policy_sha256': sha(policy_bytes), 'accuracy': str(values['accuracy']),
        'slice_accuracy': str(values['slice_accuracy']), 'features': features,
        'required_features': policy['required_features'],
        'minimums': {field: str(score(policy['min_'+field])) for field in values},
        'gate': 'REJECTED' if failures else 'TECHNICAL PASS ONLY', 'failed_checks': failures,
        'local_pointer': 'baseline-30', 'pointer_before_sha256': sha(before),
        'pointer_after_sha256': sha(after), 'promotion': 'HELD', 'hosted_jobs': 'NOT RUN',
    }
    return result, 1 if failures else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case', choices=('quality', 'compatibility'))
    parser.add_argument('--workspace', type=Path, default=Path('.'))
    args = parser.parse_args()
    try:
        report, code = check(args.workspace, args.case)
        evidence = args.workspace/'evidence'
        evidence.mkdir(exist_ok=True)
        # Keep one separate immutable-by-convention receipt per input; use a new copy to repeat.
        with (evidence/f'{args.case}.json').open('x', encoding='utf-8', newline='\n') as stream:
            stream.write(json.dumps(report, indent=2) + '\n')
        print(json.dumps(report, indent=2))
        return code
    except (ValueError, OSError, ArithmeticError) as error:
        print(json.dumps({'promotion': 'HELD', 'input_error': str(error), 'hosted_jobs': 'NOT RUN'}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
