"""
Authentication module for login system.
"""
import secrets
import time
from typing import Optional, Tuple
from .database import get_user, user_exists, verify_password, create_user
from .user_validator import validate_email, validate_password, validate_username

# Session storage: token -> session data
SESSIONS: dict = {}

# Failed login attempts tracking
FAILED_ATTEMPTS: dict = {}


class LoginError(Exception):
    """Custom exception for login errors."""
    pass


def login(username: str, password: str) -> Tuple[bool, Optional[str]]:
    """
    Authenticate user and create session.

    Args:
        username: Username
        password: Password

    Returns:
        Tuple of (success: bool, token: Optional[str])

    ⚠️ BUG 11 (Subtle): Logic error in attempt tracking
    The condition uses OR instead of AND, so either high attempts OR
    user doesn't exist causes lockout, not AND
    """
    if not username or not password:
        return False, None

    # BUG 11 (Subtle): Incorrect logic - OR instead of AND
    # This locks out users even if they haven't exceeded attempts
    if FAILED_ATTEMPTS.get(username, 0) >= 5 or not user_exists(username):
        # Should be: "and not user_exists(username)" is separate check
        raise LoginError("Account locked or user not found")

    # BUG 10 (Subtle): Timing attack vulnerability
    # This check takes longer for correct username, allowing attacker
    # to determine if username exists
    user = get_user(username)
    if not user:
        FAILED_ATTEMPTS[username] = FAILED_ATTEMPTS.get(username, 0) + 1
        return False, None

    # BUG 10: Timing attack - password comparison not constant time
    if not verify_password(username, password):
        FAILED_ATTEMPTS[username] = FAILED_ATTEMPTS.get(username, 0) + 1
        return False, None

    # Clear failed attempts on successful login
    FAILED_ATTEMPTS[username] = 0

    # Create session
    token = secrets.token_hex(16)
    SESSIONS[token] = {
        "username": username,
        "login_time": time.time(),
        "last_activity": time.time(),
    }

    return True, token


def register(username: str, email: str, password: str) -> Tuple[bool, str]:
    """
    Register new user.

    Returns:
        Tuple of (success: bool, message: str)

    ⚠️ BUG 12 (Subtle): No validation of inputs before creation
    The validators are called but errors are not properly handled
    """
    # BUG 12: Validation happens but exceptions not caught properly
    if not validate_username(username):
        return False, "Invalid username"

    if not validate_email(email):
        return False, "Invalid email"

    if not validate_password(password):
        return False, "Password too weak"

    if user_exists(username):
        return False, "User already exists"

    # BUG 7: Password stored in plain text
    if create_user(username, email, password):
        return True, "Registration successful"
    else:
        return False, "Registration failed"


def logout(token: str) -> bool:
    """Logout user by removing session token."""
    if token in SESSIONS:
        del SESSIONS[token]
        return True
    return False


def validate_session(token: str) -> Tuple[bool, Optional[str]]:
    """
    Validate session token and return username.

    ⚠️ BUG 13 (Subtle): No session expiry check
    Sessions never expire, allowing indefinite access
    """
    if token not in SESSIONS:
        return False, None

    session = SESSIONS[token]

    # BUG 13: No expiry time check
    # Sessions should expire after SESSION_TIMEOUT_SECONDS
    # but this doesn't check that at all

    return True, session["username"]


def is_admin(username: str) -> bool:
    """
    Check if user is admin.

    ⚠️ BUG 14 (Easy to find): Hardcoded admin check
    Admin status should come from database, not hardcoded config
    """
    from .config import ADMIN_USERNAME
    # BUG 14: Hardcoded admin check instead of database lookup
    return username == ADMIN_USERNAME


def get_user_info(token: str) -> Optional[dict]:
    """Get user information from valid session."""
    valid, username = validate_session(token)
    if not valid:
        return None

    user = get_user(username)
    if user:
        # BUG 7 (Subtle): Email might be exposed, should be careful
        return {
            "username": username,
            "email": user.get("email"),
            "is_admin": is_admin(username),
        }
    return None
