
import pytest
from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash

VALID_USER = {
    "username": "testuser1",
    "email": "testuser1@example.com",
    "password": "Test@12345",
}


# ---------- Helpers ----------

def register(client, **overrides):
    data = {**VALID_USER, **overrides}
    return client.post("/register", data=data, follow_redirects=True)


def login(client, email=VALID_USER["email"], password=VALID_USER["password"]):
    return client.post(
        "/login",
        data={"email": email, "password": password},
        follow_redirects=True
    )


def count_users(flask_app):
    from app import User
    with flask_app.app_context():
        return User.query.count()


def stored_hash(flask_app, email):
    from app import User
    with flask_app.app_context():
        return User.query.filter_by(email=email).first().password


# ---------- Register ----------

class TestRegister:

    def test_register_page_loads(self, client):
        assert client.get("/register").status_code == 200

    def test_register_success(self, client, flask_app):
        response = register(client)
        assert b"Registration successful!" in response.data
        assert count_users(flask_app) == 1

    def test_password_is_hashed(self, client, flask_app):
        register(client)
        hashed = stored_hash(flask_app, VALID_USER["email"])
        assert hashed != VALID_USER["password"]
        assert hashed.startswith("pbkdf2:sha256")
        assert check_password_hash(hashed, VALID_USER["password"])

    def test_duplicate_email_rejected(self, client, flask_app):
        register(client)
        response = register(client, username="another_name")
        assert b"Email already registered!" in response.data
        assert count_users(flask_app) == 1

    def test_missing_field_returns_400(self, client):
        response = client.post(
            "/register",
            data={"email": "a@example.com", "password": "x"}
        )
        assert response.status_code == 400

    def test_duplicate_username_crashes(self, client):
        """KNOWN DEFECT: username duplicate validation missing."""
        register(client)
        with pytest.raises(IntegrityError):
            register(client, email="other@example.com")

    @pytest.mark.xfail(reason="KNOWN DEFECT: server-side validation missing")
    def test_empty_fields_rejected(self, client, flask_app):
        register(client, username="", email="", password="")
        assert count_users(flask_app) == 0


# ---------- Login ----------

class TestLogin:

    def test_login_page_loads(self, client):
        assert client.get("/login").status_code == 200

    def test_login_success(self, client):
        register(client)
        response = login(client)
        assert b"Login successful!" in response.data
        assert b"testuser1" in response.data

    @pytest.mark.parametrize(
        "email, password",
        [
            ("testuser1@example.com", "WrongPass1"),
            ("nouser@example.com", "Test@12345"),
            ("testuser1@example.com", ""),
            ("", "Test@12345"),
        ],
    )
    def test_login_invalid_credentials(self, client, email, password):
        register(client)
        response = login(client, email=email, password=password)
        assert b"Invalid email or password." in response.data


# ---------- Access Control / Logout ----------

class TestAccessControl:

    def test_dashboard_redirects_when_logged_out(self, client):
        response = client.get("/dashboard")
        assert response.status_code == 302
        assert "/login" in response.headers["Location"]

    def test_dashboard_shows_warning_message(self, client):
        response = client.get("/dashboard", follow_redirects=True)
        assert b"Please log in to access the dashboard." in response.data

    def test_logout_clears_session(self, client):
        register(client)
        login(client)
        response = client.get("/logout", follow_redirects=True)
        assert b"Logged out successfully!" in response.data
        assert client.get("/dashboard").status_code == 302
