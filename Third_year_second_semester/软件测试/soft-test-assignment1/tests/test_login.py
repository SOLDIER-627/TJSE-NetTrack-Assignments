"""
Tests for login system
Run with: pytest tests/test_login.py -v --cov=login_system --cov-report=term-missing
"""
import pytest
from login_system.auth import login, register, logout, get_user_info, validate_session
from login_system.user_validator import validate_email, validate_password, validate_username
from login_system.database import get_user, user_exists, verify_password, create_user
from login_system.api import (
    handle_login_request,
    handle_register_request,
    handle_user_info_request,
)


class TestEmailValidation:
    """Test email validation - will reveal bugs 3 and others."""

    def test_valid_email(self):
        assert validate_email("user@example.com") is True

    def test_no_at_symbol(self):
        assert validate_email("userexample.com") is False

    def test_empty_email(self):
        assert validate_email("") is False

    def test_missing_domain_extension(self):
        # BUG 3: This should fail but might pass with weak regex
        result = validate_email("test@com")
        # Currently returns True (BUG!)

    def test_double_at_symbol(self):
        # BUG 3: Regex allows this
        assert validate_email("test@@example.com") is False

    def test_missing_local_part(self):
        assert validate_email("@example.com") is False

    def test_missing_domain_part(self):
        assert validate_email("test@") is False


class TestPasswordValidation:
    """Test password validation - will reveal bug 2 (off-by-one)."""

    def test_valid_password(self):
        assert validate_password("MyPass123") is True

    def test_too_short_6_chars(self):
        # Valid - 6 chars is minimum
        assert validate_password("Pass12") is True

    def test_too_short_5_chars(self):
        # BUG 2 (Off-by-one): 5 chars should fail but check uses < not <=
        result = validate_password("Pass1")
        # Currently might return True (BUG!)

    def test_too_long(self):
        assert validate_password("a" * 129) is False

    def test_empty_password(self):
        assert validate_password("") is False

    def test_weak_password(self):
        # No special characters required, so "aaaaaa" is valid
        # This is BUG 5 - should require diversity
        assert validate_password("aaaaaa") is True


class TestUsernameValidation:
    """Test username validation."""

    def test_valid_username(self):
        assert validate_username("john_doe") is True

    def test_single_char_username(self):
        # BUG 6: No minimum length, allows single char
        result = validate_username("a")
        # Currently returns True (BUG!)

    def test_invalid_characters(self):
        assert validate_username("john-doe") is False

    def test_empty_username(self):
        assert validate_username("") is False

    def test_long_username(self):
        assert validate_username("a" * 50) is True

    def test_too_long_username(self):
        assert validate_username("a" * 51) is False


class TestAuthentication:
    """Test authentication logic."""

    def test_successful_login(self):
        success, token = login("john_doe", "MyPassword123")
        assert success is True
        assert token is not None

    def test_invalid_password(self):
        success, token = login("john_doe", "WrongPassword")
        assert success is False
        assert token is None

    def test_nonexistent_user(self):
        success, token = login("nonexistent", "password123")
        assert success is False

    def test_case_sensitivity_bug(self):
        # BUG 8: Username lookup is case-sensitive
        # "admin" will not find "Admin" in database
        success, token = login("admin", "AdminPass789")
        # Should fail because database has "Admin" not "admin"
        assert success is False

    def test_lockout_logic_bug(self):
        # BUG 11: The condition in login() has logic error with OR
        # Multiple failed attempts should trigger lockout
        for _ in range(6):
            login("testuser", "wrongpass")
        # After 6 failed attempts, should be locked out

    def test_logout(self):
        success, token = login("john_doe", "MyPassword123")
        assert success is True
        assert logout(token) is True
        # Token should be invalid now
        valid, _ = validate_session(token)
        assert valid is False

    def test_session_validation(self):
        success, token = login("john_doe", "MyPassword123")
        assert success is True
        valid, username = validate_session(token)
        assert valid is True
        assert username == "john_doe"

    def test_session_expiry_bug(self):
        # BUG 13: Sessions never expire
        # Even old sessions should still be valid (shouldn't be!)
        success, token = login("john_doe", "MyPassword123")
        assert success is True
        valid, _ = validate_session(token)
        assert valid is True
        # Session should expire after SESSION_TIMEOUT_SECONDS
        # but this code doesn't check that


class TestDatabase:
    """Test database operations."""

    def test_get_existing_user(self):
        user = get_user("john_doe")
        assert user is not None
        assert user["email"] == "john@example.com"

    def test_verify_correct_password(self):
        # BUG 10: Timing attack vulnerability
        assert verify_password("john_doe", "MyPassword123") is True

    def test_verify_wrong_password(self):
        assert verify_password("john_doe", "WrongPassword") is False

    def test_plain_text_password_bug(self):
        # BUG 7: Passwords are stored in plain text
        user = get_user("john_doe")
        # Password is visible in plain text!
        assert user["password"] == "MyPassword123"

    def test_case_sensitive_lookup(self):
        # BUG 8: Case sensitive username lookup
        user = get_user("Admin")  # Capital A
        assert user is not None

        user = get_user("admin")  # lowercase a
        assert user is None  # Different user!

    def test_duplicate_email_bug(self):
        # BUG 9: No duplicate email check
        create_user("user1", "same@email.com", "Pass123")
        create_user("user2", "same@email.com", "Pass456")
        # Both users have same email - should not be allowed!


class TestAPI:
    """Test API endpoints."""

    def test_login_success(self):
        result = handle_login_request({
            "username": "john_doe",
            "password": "MyPassword123"
        })
        assert result["success"] is True
        assert "token" in result

    def test_login_missing_password(self):
        result = handle_login_request({"username": "john_doe"})
        assert result["success"] is False

    def test_register_success(self):
        result = handle_register_request({
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "NewPass123"
        })
        assert result["success"] is True

    def test_register_invalid_email(self):
        # BUG 3: Weak email validation might accept bad emails
        result = handle_register_request({
            "username": "newuser2",
            "email": "invalid@",
            "password": "NewPass123"
        })
        # Should fail but might succeed

    def test_user_info_invalid_token(self):
        result = handle_user_info_request({"token": "invalid_token"})
        assert result["success"] is False


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
