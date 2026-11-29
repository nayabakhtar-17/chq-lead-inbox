import os
import sys

import pytest

# Let the tests import app.py, scoring.py, etc. from the project folder.
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app import create_app


@pytest.fixture
def app(tmp_path):
    """A fresh app with its OWN temporary database file (never the real leads.db)."""
    return create_app({"DATABASE": str(tmp_path / "test.db"), "TESTING": True})


@pytest.fixture
def client(app):
    return app.test_client()
