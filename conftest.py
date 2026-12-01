import os
import socket
import tempfile
import threading
import time
from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from werkzeug.serving import make_server

_TMP_DIR = tempfile.mkdtemp(prefix="sqe_tests_")
os.environ["DATABASE_URL"] = "sqlite:///" + (Path(_TMP_DIR) / "test.db").as_posix()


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


def _get_free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="session")
def live_server(flask_app):
    """Background thread mein Flask server chalata hai Selenium tests ke liye."""
    port = _get_free_port()
    server = make_server("127.0.0.1", port, flask_app)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    time.sleep(0.5)
    yield f"http://127.0.0.1:{port}"
    server.shutdown()


@pytest.fixture
def driver(clean_db):
    """Har UI test ke liye clean headless Chrome browser."""
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")

    browser = webdriver.Chrome(options=options)
    browser.implicitly_wait(2)
    yield browser
    browser.quit()