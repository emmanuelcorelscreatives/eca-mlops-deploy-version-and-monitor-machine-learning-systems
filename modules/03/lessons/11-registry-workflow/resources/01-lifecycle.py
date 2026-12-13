MLOps: Deploy, Version and Monitor Machine-Learning Systems — Lesson 11: Registry workflow
Resource: lifecycle.py
Purpose: A runnable local exercise for assigning and inspecting one lifecycle state per illustrative model version.

import json
import sys
from pathlib import Path

FILE = Path('lifecycle.json')
STATES = {'candidate', 'approved', 'retired'}
ALLOWED = {
    'candidate': {'approved', 'retired'},
    'approved': {'retired'},
    'retired': set(),
}


def save(data):
    FILE.write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')


def main():
    args = sys.argv[1:]

    if args == ['init']:
        if FILE.exists():
            sys.exit('lifecycle.json already exists; nothing was overwritten.')
        save({
            'model_name': 'claims-risk',
            'versions': {
                '1': {'lifecycle_state': 'approved'},
                '2': {'lifecycle_state': 'candidate'},
                '3': {'lifecycle_state': 'candidate'},
            },
        })
        print('Created lifecycle.json with illustrative version states.')
        return

    if not FILE.exists():
        sys.exit('Run python lifecycle.py init first.')
    data = json.loads(FILE.read_text(encoding='utf-8'))

    if args == ['list']:
        for version, record in data['versions'].items():
            print(f"{data['model_name']} version {version}: {record['lifecycle_state']}")
        return

    if len(args) == 3 and args[0] == 'set':
        version, new_state = args[1], args[2]
        if version not in data['versions']:
            sys.exit(f'Unknown version: {version}')
        if new_state not in STATES:
            sys.exit(f'Unknown state: {new_state}. Use candidate, approved, or retired.')
        old_state = data['versions'][version]['lifecycle_state']
        if new_state not in ALLOWED[old_state]:
            sys.exit(f'Change not allowed: {old_state} to {new_state}.')
        data['versions'][version]['lifecycle_state'] = new_state
        save(data)
        print(f'Version {version}: {old_state} to {new_state}')
        return

    sys.exit('Use init, list, or set VERSION STATE.')


if __name__ == '__main__':
    main()


Verified course plan date: 2026-11-04