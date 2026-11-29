import hmac
import ipaddress
import os
import sys

from flask import Flask, request
from flask_restful import Api, Resource, abort

import model


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RENEWAL_RATES_COLLECTION = 'renewal_rates'
API_KEY_HEADER = 'X-API-Key'

# Allowed range for each optional model parameter in a POST body.
PARAM_RANGES = {
    'alpha': (0.0, 1.0),
    'alpha2': (0.0, 1.0),
    'w3': (0.0, 1.0),
    'w4': (0.0, 1.0),
    'eta': (0.0, 1.0),
    'dt': (0.01, 2.0),
    'o0': (0.0, 1.0),
    'steps': (1, 10000),
}


class FirestoreStore:
    """Stores scenarios in Cloud Firestore.

    The connection is opened on first use, so importing this module (for
    example from the tests) does not need a service account key.
    """

    def __init__(self, credentials_path=None):
        self.credentials_path = credentials_path or os.environ.get(
            'FIREBASE_CREDENTIALS', os.path.join(BASE_DIR, 'key.json')
        )
        self._db = None

    @property
    def db(self):
        if self._db is None:
            import firebase_admin
            from firebase_admin import credentials, firestore

            if not os.path.exists(self.credentials_path):
                raise RuntimeError(
                    "Firebase service account key not found at {}. Put your "
                    "JSON key there, or set FIREBASE_CREDENTIALS to its "
                    "path.".format(self.credentials_path)
                )
            if not firebase_admin._apps:
                cred = credentials.Certificate(self.credentials_path)
                firebase_admin.initialize_app(cred)
            self._db = firestore.client()
        return self._db

    @property
    def _collection(self):
        return self.db.collection(RENEWAL_RATES_COLLECTION)

    def list(self):
        return {doc.id: doc.to_dict() for doc in self._collection.stream()}

    def get(self, scenario_id):
        snapshot = self._collection.document(scenario_id).get()
        return snapshot.to_dict() if snapshot.exists else None

    def create(self, data):
        """Save `data` under the next renewal_rateN id and return the id."""
        from firebase_admin import firestore

        counter_ref = self.db.collection('meta').document('renewal_rate_counter')

        @firestore.transactional
        def reserve(transaction):
            snapshot = counter_ref.get(transaction=transaction)
            last_id = snapshot.to_dict().get('value', 0) if snapshot.exists else 0
            transaction.set(counter_ref, {'value': last_id + 1})
            return 'renewal_rate{}'.format(last_id + 1)

        scenario_id = reserve(self.db.transaction())
        self._collection.document(scenario_id).set(data)
        return scenario_id

    def update(self, scenario_id, fields):
        # merge=True keeps the stored inputs/intermediates intact
        self._collection.document(scenario_id).set(fields, merge=True)

    def replace(self, scenario_id, data):
        """Overwrite the whole document (used by scripts/recompute_scenarios.py)."""
        self._collection.document(scenario_id).set(data)

    def delete(self, scenario_id):
        self._collection.document(scenario_id).delete()


def request_data():
    """Read a JSON or form-encoded request body as a dict."""
    if request.is_json:
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            abort(400, message='Request body must be a JSON object')
        return data
    return request.form


def parse_number(data, name, low, high, errors, integer=False):
    raw = data.get(name)
    try:
        value = int(raw) if integer else float(raw)
    except (TypeError, ValueError):
        kind = 'an integer' if integer else 'a number'
        errors[name] = '{} must be {}'.format(name, kind)
        return None
    if not low <= value <= high:
        errors[name] = '{} must be between {} and {}'.format(name, low, high)
        return None
    return value


def build_scenario(inputs, params=None):
    """Run the model and return the document stored for one scenario.

    inputs: dict with X1..X5. params: full or partial parameter dict;
    missing values use model.DEFAULT_PARAMS.
    """
    params = {**model.DEFAULT_PARAMS, **(params or {})}
    inputs = {name: inputs[name] for name in model.INPUT_NAMES}
    outcome = model.simulate(
        *(inputs[name] for name in model.INPUT_NAMES), **params
    )
    # X1..X5 are stored both at the top level and nested under 'inputs'.
    return {
        **inputs,
        'inputs': dict(inputs),
        'parameters': params,
        'intermediates': {
            'h1': outcome['h1'],
            'h2': outcome['h2'],
            'h3': outcome['h3'],
            'h4': outcome['h4'],
            's': outcome['aggregated'],
        },
        'renewal_rate': outcome['final'],
    }


class RenewalRate(Resource):
    """A single scenario: read, update the renewal_rate, or delete."""

    def __init__(self, store):
        self.store = store

    def _get_or_404(self, scenario_id):
        scenario = self.store.get(scenario_id)
        if scenario is None:
            abort(404, message="Renewal rate {} doesn't exist".format(scenario_id))
        return scenario

    def get(self, renewal_rate_id):
        return self._get_or_404(renewal_rate_id)

    def delete(self, renewal_rate_id):
        self._get_or_404(renewal_rate_id)
        self.store.delete(renewal_rate_id)
        return '', 204

    def put(self, renewal_rate_id):
        scenario = self._get_or_404(renewal_rate_id)
        errors = {}
        value = parse_number(request_data(), 'renewal_rate', 0.0, 1.0, errors)
        if errors:
            abort(400, message=errors)
        self.store.update(renewal_rate_id, {'renewal_rate': value})
        scenario['renewal_rate'] = value
        return scenario, 200


class RenewalRateList(Resource):
    """All scenarios: list them, or POST inputs to compute a new one."""

    def __init__(self, store):
        self.store = store

    def get(self):
        return self.store.list()

    def post(self):
        data = request_data()
        errors = {}

        inputs = {}
        for name in model.INPUT_NAMES:
            if data.get(name) is None:
                errors[name] = '{} is required'.format(name)
                continue
            inputs[name] = parse_number(data, name, 0.0, 1.0, errors)

        # Optional parameter overrides; anything not given uses the defaults.
        params = dict(model.DEFAULT_PARAMS)
        for name, (low, high) in PARAM_RANGES.items():
            if data.get(name) is not None:
                params[name] = parse_number(
                    data, name, low, high, errors, integer=(name == 'steps')
                )

        if errors:
            abort(400, message=errors)

        result = build_scenario(inputs, params)
        scenario_id = self.store.create(result)
        return {scenario_id: result}, 201


def create_app(store=None, api_key=None):
    """Build the Flask app.

    store:   storage backend (defaults to Firestore).
    api_key: if set, every request must send it in the X-API-Key header.
             Defaults to the RENEWAL_API_KEY environment variable.
    """
    if store is None:
        store = FirestoreStore()
    if api_key is None:
        api_key = os.environ.get('RENEWAL_API_KEY') or None

    app = Flask(__name__)
    app.config['API_KEY'] = api_key

    if api_key:
        @app.before_request
        def require_api_key():
            sent = request.headers.get(API_KEY_HEADER, '')
            if not hmac.compare_digest(sent.encode(), api_key.encode()):
                return {'message': 'Missing or invalid {} header'.format(
                    API_KEY_HEADER)}, 401

    api = Api(app)
    kwargs = {'store': store}
    api.add_resource(RenewalRateList, '/renewal_rates',
                     resource_class_kwargs=kwargs)
    api.add_resource(RenewalRate, '/renewal_rates/<renewal_rate_id>',
                     resource_class_kwargs=kwargs)
    return app


def is_loopback(host):
    if host == 'localhost':
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


if __name__ == '__main__':
    host = os.environ.get('API_HOST', '127.0.0.1')
    port = int(os.environ.get('API_PORT', '5000'))
    app = create_app()

    if not is_loopback(host) and not app.config['API_KEY']:
        sys.exit(
            "Refusing to listen on {} without authentication. Set "
            "RENEWAL_API_KEY, or use API_HOST=127.0.0.1.".format(host)
        )

    app.run(host=host, port=port)
