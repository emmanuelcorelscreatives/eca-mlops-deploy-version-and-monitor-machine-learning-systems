"""Pure L30/L31 gate and staging handoff. No transport, authorization or writes."""
import argparse
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re
from types import MappingProxyType

MEMBERS = frozenset({'model.bytes', 'manifest.json', 'input.json', 'evaluation.json',
                     'requirements.lock', 'baseline-manifest.json', 'baseline-evaluation.json',
                     'contract.json'})
MAX_FILE = 1024 * 1024  # Teaching handoff only, not a production model loader.


class Held(ValueError):
    """A required check did not establish the handoff."""


def need(condition, reason):
    if not condition:
        raise Held(reason)


def digest(raw):
    return sha256(raw).hexdigest()


def encode(value):
    return (json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()


def record(raw, keys):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            need(key not in result, f'duplicate field: {key}')
            result[key] = value
        return result

    def nonfinite(token):
        raise Held(f'invalid number: {token}')

    result = json.loads(raw.decode('utf-8'), parse_float=Decimal,
                        object_pairs_hook=unique, parse_constant=nonfinite)
    need(isinstance(result, dict) and result.keys() == set(keys.split()),
         f'expected exact fields: {keys}')
    return result


def label(value):
    return isinstance(value, str) and bool(value.strip()) and value == value.strip()


def hex_id(value, length=64):
    return isinstance(value, str) and len(value) == length and re.fullmatch('[0-9a-f]+', value) is not None


def names(values):
    return (isinstance(values, list) and bool(values) and all(label(v) for v in values)
            and len(values) == len(set(values)))


def score(value):
    need(type(value) in (int, Decimal) and 0 <= value <= 1,
         'accuracy must be a number in [0, 1]')
    # Bound precision before conversion; compare the two-point limit exactly.
    need(not isinstance(value, Decimal) or (-6 <= value.as_tuple().exponent <= 0),
         'accuracy must have at most six decimal places')
    return Fraction(value)


def gate(inputs, context_raw):
    """Return deterministic gate.json bytes for a passing handoff; otherwise raise Held."""
    inputs = dict(inputs)
    need(inputs.keys() == MEMBERS, 'incorrect checks package inventory')
    context = record(context_raw, 'repository workflow commit run_id run_attempt environment '
                    'evaluation_set_sha256 slices triggering_actor')
    need(all(label(context[k]) for k in ('repository', 'workflow', 'run_id', 'triggering_actor'))
         and hex_id(context['commit'], 40) and type(context['run_attempt']) is int
         and context['run_attempt'] > 0 and context['environment'] == 'staging'
         and hex_id(context['evaluation_set_sha256']) and names(context['slices']), 'invalid run context')
    contract = record(inputs['contract.json'], 'schema ordered_features')
    need(label(contract['schema']) and names(contract['ordered_features'])
         and record(inputs['input.json'], 'schema ordered_features') == contract,
         'candidate schema differs from contract')
    need(bool(inputs['requirements.lock'].strip()), 'empty dependency lock')
    reports = []
    versions = []
    for prefix in ('', 'baseline-'):
        manifest_raw = inputs[prefix+'manifest.json']
        report_raw = inputs[prefix+'evaluation.json']
        manifest = record(manifest_raw, 'model_version model_sha256 dataset_id code_id')
        need(all(label(manifest[k]) for k in ('model_version', 'dataset_id', 'code_id'))
             and hex_id(manifest['model_sha256']), 'invalid model manifest')
        report = record(report_raw, 'model_version model_sha256 manifest_sha256 '
                        'evaluation_set_sha256 overall_accuracy slices')
        need(report['model_version'] == manifest['model_version']
             and report['model_sha256'] == manifest['model_sha256']
             and report['manifest_sha256'] == digest(manifest_raw),
             'evaluation does not bind the named model and manifest')
        need(report['evaluation_set_sha256'] == context['evaluation_set_sha256'],
             'evaluation set differs from expected common set')
        need(isinstance(report['slices'], dict) and report['slices'].keys() == set(context['slices']),
             'required slice names differ or are missing')
        reports.append({'overall': score(report['overall_accuracy']),
                        'slices': {name: score(v) for name, v in report['slices'].items()}})
        versions.append(manifest['model_version'])
        if not prefix:
            need(bool(inputs['model.bytes']) and digest(inputs['model.bytes']) == manifest['model_sha256'],
                 'model bytes differ from candidate manifest')
    need(versions[0] != versions[1], 'candidate and baseline version must differ')
    candidate, baseline = reports
    need(candidate['overall'] >= baseline['overall'], 'overall accuracy below baseline')
    for name in sorted(context['slices']):
        need(candidate['slices'][name] >= baseline['slices'][name] - Fraction(2, 100),
             f'slice accuracy below bound: {name}')
    return encode({'schema': 'l30-bound-gate-v1', 'passed': True, 'context_sha256': digest(context_raw),
                   'candidate_version': versions[0], 'baseline_version': versions[1],
                   'members': {name: digest(raw) for name, raw in inputs.items()},
                   'accuracy': [{ 'overall': str(group['overall']),
                                  'slices': {name: str(v) for name, v in group['slices'].items()}}
                                for group in reports]})


def fingerprint(package):
    """Hash a canonical name-to-byte-digest map, not a filename or archive timestamp."""
    return digest(encode({name: digest(raw) for name, raw in package.items()}))


def prepare_stage(package, context_raw, review_raw):
    """Consume a snapshot; return the exact verified bytes and a dry-run receipt.

    Trust prerequisite: a caller outside this lab must supply independently
    authenticated context and the effective review, not package-supplied claims.
    This function checks binding only; it never grants release authority.
    """
    snapshot = dict(package)
    need(snapshot.keys() == MEMBERS | {'gate.json'}, 'incorrect staging package inventory')
    computed = gate({name: snapshot[name] for name in MEMBERS}, context_raw)
    need(snapshot['gate.json'] == computed, 'gate bytes differ from recomputed evidence')
    context = json.loads(context_raw)
    review = record(review_raw, 'repository workflow commit run_id run_attempt environment '
                    'state reviewer rationale package_sha256')
    for key in ('repository', 'workflow', 'commit', 'run_id', 'run_attempt', 'environment'):
        need(type(review[key]) is type(context[key]) and review[key] == context[key],
             f'review context mismatch: {key}')
    need(review['state'] == 'approved' and label(review['reviewer']) and label(review['rationale']),
         'effective approval with reviewer and reason is required')
    need(review['reviewer'] != context['triggering_actor'], 'separate reviewer required')
    package_sha = fingerprint(snapshot)
    need(review['package_sha256'] == package_sha, 'review does not identify the exact checked package')
    return MappingProxyType(snapshot), {
        'result': 'DRY_RUN_MATCH', 'promotion': 'HELD', 'authorization_verified': False,
        'package_sha256': package_sha, 'model_sha256': digest(snapshot['model.bytes']),
        'gate_sha256': digest(computed), 'context_sha256': digest(context_raw),
        'review_sha256': digest(review_raw),
    }


def read(path):
    need(path.is_file() and not path.is_symlink(), 'expected regular local file')
    with path.open('rb') as stream:
        raw = stream.read(MAX_FILE + 1)
    need(len(raw) <= MAX_FILE, 'file exceeds teaching size limit')
    return raw


def pinned(path, expected):
    raw = read(path)
    need(hex_id(expected) and digest(raw) == expected, 'external evidence pin mismatch')
    return raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('check', 'stage-dry-run'))
    parser.add_argument('package', type=Path)
    parser.add_argument('--context', type=Path, required=True)
    parser.add_argument('--context-sha256', required=True)
    parser.add_argument('--review', type=Path)
    parser.add_argument('--review-sha256')
    args = parser.parse_args()
    try:
        names_on_disk = {p.name for p in args.package.iterdir()}
        allowed = MEMBERS if args.mode == 'check' else MEMBERS | {'gate.json'}
        need(names_on_disk == allowed, 'incorrect package inventory')
        package = {name: read(args.package/name) for name in sorted(allowed)}
        ctx = pinned(args.context, args.context_sha256)
        if args.mode == 'check':
            need(args.review is None and args.review_sha256 is None, 'checks do not take review evidence')
            print(gate(package, ctx).decode(), end='')
        else:
            need(args.review is not None and args.review_sha256 is not None, 'external review and pin required')
            _, receipt = prepare_stage(package, ctx, pinned(args.review, args.review_sha256))
            print(encode(receipt).decode(), end='')
        return 0
    except (OSError, ValueError, ArithmeticError, TypeError) as error:
        print(encode({'result': 'REJECTED', 'reason': str(error), 'promotion': 'HELD'}).decode(), end='')
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
