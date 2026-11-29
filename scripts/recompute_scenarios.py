"""Recompute scenarios that were saved with the old API timing.

Scenarios saved before model.py existed have no "parameters" field. Their
renewal_rate came from eta=0.03, dt=0.02, O(0)=0.1, 800 steps, which stops
well short of the settled value. This script recomputes them with the
current defaults and keeps their ids.

Dry run (default) - only lists what would change:

    myenv/bin/python scripts/recompute_scenarios.py

Apply - writes a JSON backup of every scenario to backups/, then overwrites
the old ones in Firestore:

    myenv/bin/python scripts/recompute_scenarios.py --apply
"""

import argparse
import datetime
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import model  # noqa: E402
from main import FirestoreStore, build_scenario  # noqa: E402


def read_inputs(doc):
    """Return X1..X5 from a stored doc, or None if any is missing/invalid."""
    nested = doc.get('inputs') or {}
    inputs = {}
    for name in model.INPUT_NAMES:
        raw = nested.get(name, doc.get(name))
        try:
            value = float(raw)
        except (TypeError, ValueError):
            return None
        if math.isnan(value) or not 0.0 <= value <= 1.0:
            return None
        inputs[name] = value
    return inputs


def plan(docs):
    """Split stored docs into (to_update, skipped).

    to_update: list of (id, old_rate, new_doc)
    skipped:   list of (id, reason)
    """
    to_update, skipped = [], []
    for scenario_id in sorted(docs, key=_id_order):
        doc = docs[scenario_id]
        if 'parameters' in doc:
            skipped.append((scenario_id, 'already up to date'))
            continue
        inputs = read_inputs(doc)
        if inputs is None:
            skipped.append((scenario_id, 'missing or invalid X1-X5'))
            continue
        to_update.append(
            (scenario_id, doc.get('renewal_rate'), build_scenario(inputs))
        )
    return to_update, skipped


def apply(store, to_update):
    for scenario_id, _, new_doc in to_update:
        store.replace(scenario_id, new_doc)


def write_backup(docs, directory):
    os.makedirs(directory, exist_ok=True)
    stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
    path = os.path.join(directory, 'scenarios-{}.json'.format(stamp))
    with open(path, 'w') as handle:
        json.dump(docs, handle, indent=2, sort_keys=True, default=str)
    return path


def _id_order(scenario_id):
    digits = ''.join(ch for ch in scenario_id if ch.isdigit())
    return (int(digits) if digits else math.inf, scenario_id)


def _fmt(value):
    try:
        return '{:.4f}'.format(float(value))
    except (TypeError, ValueError):
        return str(value)


def print_report(to_update, skipped):
    if to_update:
        header = '{:<18} {:>5} {:>5} {:>5} {:>5} {:>5}  {:>8} -> {:>8}'.format(
            'Scenario', 'X1', 'X2', 'X3', 'X4', 'X5', 'old rate', 'new rate')
        print(header)
        print('-' * len(header))
        for scenario_id, old_rate, new_doc in to_update:
            x = new_doc['inputs']
            print('{:<18} {:>5} {:>5} {:>5} {:>5} {:>5}  {:>8} -> {:>8}'.format(
                scenario_id, *('{:.2f}'.format(x[n]) for n in model.INPUT_NAMES),
                _fmt(old_rate), _fmt(new_doc['renewal_rate'])))
    for scenario_id, reason in skipped:
        print('skip {}: {}'.format(scenario_id, reason))
    print('\n{} to recompute, {} skipped.'.format(len(to_update), len(skipped)))
    print('Note: a renewal_rate changed by hand with PUT will also be replaced.')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('--apply', action='store_true',
                        help='write a backup, then overwrite the old scenarios')
    parser.add_argument('--backup-dir', default=os.path.join(ROOT, 'backups'))
    args = parser.parse_args(argv)

    store = FirestoreStore()
    docs = store.list()
    to_update, skipped = plan(docs)
    print_report(to_update, skipped)

    if not args.apply:
        print('Dry run: nothing changed. Re-run with --apply to write.')
        return 0
    if not to_update:
        print('Nothing to do.')
        return 0

    backup = write_backup(docs, args.backup_dir)
    print('Backup of all {} scenarios written to {}'.format(len(docs), backup))
    apply(store, to_update)
    print('Recomputed {} scenarios.'.format(len(to_update)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
