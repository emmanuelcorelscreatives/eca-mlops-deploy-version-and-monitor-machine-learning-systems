"""Prepare inert offline input files and, only on a gate pass, a local evidence copy."""
import argparse
import json
from pathlib import Path

from offline_review import FILES, RUN_KIND, comparison, digest, read_files


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(json.dumps(value, indent=2, sort_keys=True) + '\n')


def make(root, case):
    root.mkdir()
    model = b'Inert ETA candidate bytes. Not a serialized model.\n'
    (root/'candidate').mkdir()
    (root/'candidate/model.bytes').write_bytes(model)
    (root/'candidate/requirements.lock').write_bytes(b'# Offline fixture: standard library only.\n')
    contract = {'schema': 'eta-v1', 'ordered_features': ['distance_km', 'stops']}
    write(root/'contracts/input.json', contract)
    write(root/'candidate/input.json', contract)
    evaluation_set = 'eta-classification-fixture-v1'
    write(root/'context.json', {'kind': RUN_KIND, 'case_id': case, 'revision': f'eta-local-{case}-v1',
                              'evaluation_set': evaluation_set, 'required_slices': ['rural', 'urban']})
    for role, version, overall, rural, urban in (
        ('baseline', 'eta-v1', 0.81, 0.81, 0.81),
        ('candidate', 'eta-v2', 0.82 if case == 'pass' else 0.81,
         0.79 if case == 'pass' else 0.78, 0.85 if case == 'pass' else 0.84),
    ):
        evaluation = root/role/'evaluation.json'
        write(evaluation, {'model_version': version, 'evaluation_set': evaluation_set,
                           'overall_accuracy': overall, 'slices': {'rural': rural, 'urban': urban}})
        manifest = {'model_version': version, 'dataset_id': f'illustrative-training-{version}',
                    'code_id': f'illustrative-source-{version}', 'evaluation_sha256': digest(evaluation.read_bytes())}
        if role == 'candidate':
            manifest['model_sha256'] = digest(model)
        write(root/role/'manifest.json', manifest)
    files = read_files(root, FILES)
    gate = comparison(files)
    if gate['passed']:
        bundle = root/'candidate-checked'
        bundle.mkdir()
        for name, raw in files.items():
            (bundle/name).write_bytes(raw)
        write(bundle/'gate.json', gate)
    print(f'Local fixtures prepared: {case}; checked evidence copy: {gate["passed"]}; promotion HELD')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case', choices=('pass', 'slice-fail'))
    parser.add_argument('workspace', type=Path)
    args = parser.parse_args()
    try:
        make(args.workspace, args.case)
    except (OSError, ValueError) as error:
        raise SystemExit(str(error))
