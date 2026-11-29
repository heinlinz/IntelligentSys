import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), 'scripts'))

import model  # noqa: E402
import recompute_scenarios as rs  # noqa: E402

INPUTS = {'X1': 0.5, 'X2': 0.7, 'X3': 0.1, 'X4': 0.6, 'X5': 0.8}

OLD_DOC = {
    **INPUTS,
    'inputs': dict(INPUTS),
    'intermediates': {'h1': 0.522, 'h2': 0.612, 'h3': 0.185464,
                      'h4': 0.185464, 's': 0.814536},
    'renewal_rate': 0.3721912730009128,
}


def test_plan_recomputes_old_docs_only(store):
    store.docs = {
        'renewal_rate2': dict(OLD_DOC),
        'renewal_rate10': {'X1': 0.1},  # incomplete
        'renewal_rate1': rs.build_scenario(INPUTS),  # already current
    }
    to_update, skipped = rs.plan(store.list())

    assert [item[0] for item in to_update] == ['renewal_rate2']
    scenario_id, old_rate, new_doc = to_update[0]
    assert old_rate == OLD_DOC["renewal_rate"]
    assert new_doc['parameters'] == model.DEFAULT_PARAMS
    assert new_doc['renewal_rate'] == pytest.approx(0.8145, abs=1e-4)
    assert dict(skipped) == {
        'renewal_rate1': 'already up to date',
        'renewal_rate10': 'missing or invalid X1-X5',
    }


def test_plan_reads_top_level_inputs_when_nested_missing():
    doc = {**INPUTS, 'renewal_rate': 0.3}
    to_update, _ = rs.plan({'renewal_rate1': doc})
    assert to_update[0][2]['inputs'] == INPUTS


def test_apply_replaces_in_place(store):
    store.docs = {'renewal_rate1': dict(OLD_DOC)}
    to_update, _ = rs.plan(store.list())
    rs.apply(store, to_update)
    assert list(store.docs) == ['renewal_rate1']
    assert store.docs['renewal_rate1']['parameters'] == model.DEFAULT_PARAMS


def test_backup_contains_every_doc(tmp_path):
    docs = {'renewal_rate1': OLD_DOC}
    path = rs.write_backup(docs, str(tmp_path))
    with open(path) as handle:
        assert json.load(handle) == docs
