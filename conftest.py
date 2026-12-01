
import os
import tempfile
from pathlib import Path

import pytest

# Tests ke liye alag temporary database.
# Ye app import hone se PEHLE set hona chahiye.
_TMP_DIR = tempfile.mkdtemp(prefix="sqe_tests_")
os.environ["DATABASE_URL"] = "sqlite:///" + (
    Path(_TMP_DIR) / "test.db"
).as_posix()


@pytest.fixture(scope="session")
def flask_app():
    from app import app as _app
    _app.config.update(TESTING=True)
    return _app


@pytest.fixture
def clean_db(flask_app):
    """Har test se pehle khali database."""
    from app import db

    with flask_app.app_context():
        db.drop_all()
        db.create_all()

    yield


@pytest.fixture
def client(flask_app, clean_db):
    return flask_app.test_client()
