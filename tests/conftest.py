import copy
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import create_app  # noqa: E402


class InMemoryStore:
    """Stand-in for FirestoreStore so the API tests need no Firebase key."""

    def __init__(self):
        self.docs = {}
        self.counter = 0

    def list(self):
        return copy.deepcopy(self.docs)

    def get(self, scenario_id):
        doc = self.docs.get(scenario_id)
        return copy.deepcopy(doc) if doc is not None else None

    def create(self, data):
        self.counter += 1
        scenario_id = 'renewal_rate{}'.format(self.counter)
        self.docs[scenario_id] = copy.deepcopy(data)
        return scenario_id

    def update(self, scenario_id, fields):
        self.docs.setdefault(scenario_id, {}).update(copy.deepcopy(fields))

    def replace(self, scenario_id, data):
        self.docs[scenario_id] = copy.deepcopy(data)

    def delete(self, scenario_id):
        del self.docs[scenario_id]


@pytest.fixture
def store():
    return InMemoryStore()


@pytest.fixture
def client(store):
    return create_app(store=store, api_key='').test_client()


@pytest.fixture
def secured_client(store):
    return create_app(store=store, api_key='s3cret').test_client()
