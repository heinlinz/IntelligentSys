import pytest

import model

EXCEL_INPUTS = (0.7, 0.6, 0.5, 0.6, 0.5)


def test_excel_worked_example():
    result = model.simulate(*EXCEL_INPUTS)
    assert result['h1'] == pytest.approx(0.330)
    assert result['h2'] == pytest.approx(0.280)
    assert result['h3'] == pytest.approx(0.4824)
    assert result['h4'] == pytest.approx(0.4824)
    assert result['aggregated'] == pytest.approx(0.5176)
    assert result['final'] == pytest.approx(0.5176, abs=1e-3)


def test_default_run_converges_to_aggregated_impact():
    for inputs in [EXCEL_INPUTS, (0.5, 0.7, 0.1, 0.6, 0.8), (0, 0, 1, 0, 0)]:
        result = model.simulate(*inputs)
        assert result['final'] == pytest.approx(result['aggregated'], abs=1e-3)


def test_trajectory_starts_at_o0_and_has_steps_plus_one_points():
    result = model.simulate(*EXCEL_INPUTS, o0=0.2, steps=7)
    assert len(result['trajectory']) == 8
    assert result['trajectory'][0] == 0.2


def test_higher_price_never_raises_renewal():
    finals = [
        model.simulate(0.7, 0.6, x3 / 10, 0.6, 0.5)['final']
        for x3 in range(11)
    ]
    assert finals == sorted(finals, reverse=True)


@pytest.mark.parametrize('index', [0, 1, 3, 4])
def test_positive_inputs_never_lower_renewal(index):
    finals = []
    for step in range(11):
        inputs = list(EXCEL_INPUTS)
        inputs[index] = step / 10
        finals.append(model.simulate(*inputs)['final'])
    assert finals == sorted(finals)


def test_outputs_stay_in_unit_range_at_the_corners():
    corners = [(a, b, c, d, e)
               for a in (0, 1) for b in (0, 1) for c in (0, 1)
               for d in (0, 1) for e in (0, 1)]
    for inputs in corners:
        result = model.simulate(*inputs)
        for key in ('h1', 'h2', 'h3', 'h4', 'aggregated', 'final'):
            assert 0.0 <= result[key] <= 1.0, (inputs, key, result[key])


def test_every_parameter_has_evidence_and_valid_references():
    from sources import PARAMETER_EVIDENCE, LINK_EVIDENCE, REFERENCES, cite
    assert set(PARAMETER_EVIDENCE) == set(model.DEFAULT_PARAMS)
    used = [r for e in PARAMETER_EVIDENCE.values() for r in e['refs']]
    used += [r for *_, refs in LINK_EVIDENCE for r in refs]
    assert set(used) <= set(REFERENCES)
    assert 'McDonald, Karg & Vocino (2013) [1]' in cite([1])
