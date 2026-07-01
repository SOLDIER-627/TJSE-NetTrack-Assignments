"""
Manual white-box baseline tests for login_system.auth.

Goal:
- High statement/branch coverage on login_system/auth.py
- Stable pass results for AI-vs-manual comparison
"""
from copy import deepcopy

import pytest

import login_system.auth as auth
import login_system.database as database


@pytest.fixture(autouse=True)
def isolate_global_state():
    """Reset mutable globals to keep tests deterministic."""
    db_snapshot = deepcopy(database.USER_DATABASE)
    auth.SESSIONS.clear()
    auth.FAILED_ATTEMPTS.clear()
    yield
    database.USER_DATABASE.clear()
    database.USER_DATABASE.update(db_snapshot)
    auth.SESSIONS.clear()
    auth.FAILED_ATTEMPTS.clear()


class TestLogin:
    def test_empty_username_or_password_returns_false(self):
        assert auth.login("", "pw") == (False, None)
        assert auth.login("john_doe", "") == (False, None)

    def test_nonexistent_user_raises_login_error(self):
        with pytest.raises(auth.LoginError):
            auth.login("ghost_user", "any_password")

    def test_too_many_failed_attempts_raises_login_error(self):
        auth.FAILED_ATTEMPTS["john_doe"] = 5
        with pytest.raises(auth.LoginError):
            auth.login("john_doe", "MyPassword123")

    def test_get_user_none_branch_increments_attempts(self, monkeypatch):
        monkeypatch.setattr(auth, "user_exists", lambda username: True)
        monkeypatch.setattr(auth, "get_user", lambda username: None)

        success, token = auth.login("synthetic_user", "irrelevant")
        assert (success, token) == (False, None)
        assert auth.FAILED_ATTEMPTS["synthetic_user"] == 1

    def test_wrong_password_increments_attempts(self):
        success, token = auth.login("john_doe", "WrongPassword")
        assert (success, token) == (False, None)
        assert auth.FAILED_ATTEMPTS["john_doe"] == 1

    def test_successful_login_creates_session_and_resets_attempts(self, monkeypatch):
        auth.FAILED_ATTEMPTS["john_doe"] = 3
        monkeypatch.setattr(auth.secrets, "token_hex", lambda _: "fixed_token")
        monkeypatch.setattr(auth.time, "time", lambda: 12345.67)

        success, token = auth.login("john_doe", "MyPassword123")
        assert success is True
        assert token == "fixed_token"
        assert auth.FAILED_ATTEMPTS["john_doe"] == 0
        assert token in auth.SESSIONS
        assert auth.SESSIONS[token]["username"] == "john_doe"
        assert auth.SESSIONS[token]["login_time"] == 12345.67
        assert auth.SESSIONS[token]["last_activity"] == 12345.67


class TestRegister:
    def test_invalid_username(self):
        assert auth.register("bad-name", "x@example.com", "Abc12345") == (
            False,
            "Invalid username",
        )

    def test_invalid_email(self):
        assert auth.register("good_name", "bad@", "Abc12345") == (
            False,
            "Invalid email",
        )

    def test_weak_password(self):
        assert auth.register("good_name", "x@example.com", "password") == (
            False,
            "Password too weak",
        )

    def test_existing_user(self):
        assert auth.register("john_doe", "john@example.com", "Abc12345") == (
            False,
            "User already exists",
        )

    def test_create_user_success(self):
        success, msg = auth.register("new_user_manual", "new@example.com", "Abc12345")
        assert (success, msg) == (True, "Registration successful")
        assert "new_user_manual" in database.USER_DATABASE

    def test_create_user_failure_path(self, monkeypatch):
        monkeypatch.setattr(auth, "validate_username", lambda _: True)
        monkeypatch.setattr(auth, "validate_email", lambda _: True)
        monkeypatch.setattr(auth, "validate_password", lambda _: True)
        monkeypatch.setattr(auth, "user_exists", lambda _: False)
        monkeypatch.setattr(auth, "create_user", lambda *_: False)

        assert auth.register("will_fail", "ok@example.com", "Abc12345") == (
            False,
            "Registration failed",
        )


class TestSessionAndInfo:
    def test_logout_true_and_false_paths(self):
        auth.SESSIONS["t1"] = {"username": "john_doe", "login_time": 1, "last_activity": 1}
        assert auth.logout("t1") is True
        assert auth.logout("missing") is False

    def test_validate_session_true_and_false_paths(self):
        assert auth.validate_session("missing") == (False, None)
        auth.SESSIONS["valid_token"] = {
            "username": "john_doe",
            "login_time": 1,
            "last_activity": 1,
        }
        assert auth.validate_session("valid_token") == (True, "john_doe")

    def test_is_admin_true_and_false_paths(self):
        assert auth.is_admin("admin") is True
        assert auth.is_admin("john_doe") is False

    def test_get_user_info_invalid_token(self):
        assert auth.get_user_info("invalid") is None

    def test_get_user_info_valid_token_returns_payload(self, monkeypatch):
        monkeypatch.setattr(auth, "validate_session", lambda _: (True, "john_doe"))
        info = auth.get_user_info("any")
        assert info is not None
        assert info["username"] == "john_doe"
        assert info["email"] == "john@example.com"
        assert info["is_admin"] is False

    def test_get_user_info_when_user_missing_returns_none(self, monkeypatch):
        monkeypatch.setattr(auth, "validate_session", lambda _: (True, "ghost"))
        monkeypatch.setattr(auth, "get_user", lambda _: None)
        assert auth.get_user_info("any") is None
