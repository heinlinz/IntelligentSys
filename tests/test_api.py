import pytest

import model

INPUTS = {'X1': 0.7, 'X2': 0.6, 'X3': 0.5, 'X4': 0.6, 'X5': 0.5}


def test_post_json_computes_and_saves(client, store):
    response = client.post('/renewal_rates', json=INPUTS)
    assert response.status_code == 201
    body = response.get_json()
    assert list(body) == ['renewal_rate1']
    scenario = body['renewal_rate1']
    assert scenario['inputs'] == INPUTS
    assert scenario['X3'] == 0.5
    assert scenario['parameters'] == model.DEFAULT_PARAMS
    assert scenario['renewal_rate'] == pytest.approx(
        model.simulate(*INPUTS.values())['final'])
    assert store.docs['renewal_rate1'] == scenario


def test_api_matches_dashboard_model(client):
    scenario = client.post('/renewal_rates', json=INPUTS).get_json()['renewal_rate1']
    expected = model.simulate(*INPUTS.values())
    assert scenario['intermediates']['s'] == pytest.approx(expected['aggregated'])
    assert scenario['renewal_rate'] == pytest.approx(expected['final'])


def test_post_form_data(client):
    response = client.post('/renewal_rates', data={k: str(v) for k, v in INPUTS.items()})
    assert response.status_code == 201


def test_post_parameter_overrides_are_used_and_stored(client):
    payload = dict(INPUTS, eta=0.03, dt=0.02, o0=0.1, steps=800)
    scenario = client.post('/renewal_rates', json=payload).get_json()['renewal_rate1']
    assert scenario['parameters']['steps'] == 800
    assert scenario['renewal_rate'] == pytest.approx(
        model.simulate(*INPUTS.values(), eta=0.03, dt=0.02, o0=0.1, steps=800)['final'])


def test_ids_are_sequential(client):
    ids = [list(client.post('/renewal_rates', json=INPUTS).get_json())[0]
           for _ in range(3)]
    assert ids == ['renewal_rate1', 'renewal_rate2', 'renewal_rate3']


@pytest.mark.parametrize('payload, field', [
    ({k: v for k, v in INPUTS.items() if k != 'X2'}, 'X2'),
    (dict(INPUTS, X1='abc'), 'X1'),
    (dict(INPUTS, X3=1.5), 'X3'),
    (dict(INPUTS, X4=-0.1), 'X4'),
    (dict(INPUTS, X5=float('nan')), 'X5'),
    (dict(INPUTS, steps=0), 'steps'),
    (dict(INPUTS, eta='fast'), 'eta'),
])
def test_post_rejects_bad_input(client, store, payload, field):
    response = client.post('/renewal_rates', json=payload)
    assert response.status_code == 400
    assert field in response.get_json()['message']
    assert store.docs == {}


def test_post_rejects_non_object_json(client):
    assert client.post('/renewal_rates', json=[1, 2]).status_code == 400


def test_list_and_get(client):
    assert client.get('/renewal_rates').get_json() == {}
    client.post('/renewal_rates', json=INPUTS)
    assert list(client.get('/renewal_rates').get_json()) == ['renewal_rate1']
    assert client.get('/renewal_rates/renewal_rate1').status_code == 200


def test_unknown_id_is_404(client):
    assert client.get('/renewal_rates/nope').status_code == 404
    assert client.put('/renewal_rates/nope', json={'renewal_rate': 0.5}).status_code == 404
    assert client.delete('/renewal_rates/nope').status_code == 404


def test_put_updates_rate_and_keeps_inputs(client, store):
    client.post('/renewal_rates', json=INPUTS)
    response = client.put('/renewal_rates/renewal_rate1', json={'renewal_rate': 0.9})
    assert response.status_code == 200
    assert response.get_json()['renewal_rate'] == 0.9
    assert store.docs['renewal_rate1']['renewal_rate'] == 0.9
    assert store.docs['renewal_rate1']['inputs'] == INPUTS


@pytest.mark.parametrize('body', [{}, {'renewal_rate': None}, {'renewal_rate': 2}])
def test_put_rejects_bad_rate(client, body):
    client.post('/renewal_rates', json=INPUTS)
    assert client.put('/renewal_rates/renewal_rate1', json=body).status_code == 400


def test_delete(client, store):
    client.post('/renewal_rates', json=INPUTS)
    assert client.delete('/renewal_rates/renewal_rate1').status_code == 204
    assert store.docs == {}


def test_api_key_required_when_configured(secured_client, store):
    assert secured_client.get('/renewal_rates').status_code == 401
    assert secured_client.get('/renewal_rates',
                              headers={'X-API-Key': 'wrong'}).status_code == 401
    assert secured_client.post('/renewal_rates', json=INPUTS).status_code == 401
    assert store.docs == {}
    ok = secured_client.get('/renewal_rates', headers={'X-API-Key': 's3cret'})
    assert ok.status_code == 200


def test_loopback_detection():
    from main import is_loopback
    assert is_loopback('127.0.0.1')
    assert is_loopback('localhost')
    assert is_loopback('::1')
    assert not is_loopback('0.0.0.0')
    assert not is_loopback('192.168.1.10')
