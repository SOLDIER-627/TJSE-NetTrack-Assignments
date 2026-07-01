"""
User input validators for email and password.
"""
import re
from .config import EMAIL_REGEX, MIN_PASSWORD_LENGTH, MAX_PASSWORD_LENGTH


def validate_email(email: str) -> bool:
    """
    Validate email format.

    ⚠️ BUG 3 (Subtle): The regex from config allows invalid emails
    Examples of invalid emails that pass:
    - "test@com" (no domain extension)
    - "test@@example.com" (double @)
    - "@example.com" (no local part)
    """
    if not email or not isinstance(email, str):
        return False

    email = email.strip()

    # Using weak regex from config
    if not re.match(EMAIL_REGEX, email):
        return False

    # Missing check for multiple @ symbols
    if email.count("@") != 1:
        return False

    parts = email.split("@")
    if not parts[0] or not parts[1]:
        return False

    # Missing check for proper domain format
    if "." not in parts[1]:
        return False

    return True


def validate_password(password: str) -> bool:
    """
    Validate password strength.

    ⚠️ BUG 2 (Subtle): Off-by-one error in length check
    The check uses < instead of <=, allowing passwords of exactly
    MIN_PASSWORD_LENGTH-1 characters (5 chars) when minimum should be 6.

    ⚠️ BUG 4 (Easy to find): No special character requirement
    Password "aaaaaa" would be valid
    """
    if not password or not isinstance(password, str):
        return False

    # BUG 2: Off-by-one error - should be <= not <
    if len(password) < MIN_PASSWORD_LENGTH:
        return False

    if len(password) > MAX_PASSWORD_LENGTH:
        return False

    # ⚠️ BUG 5 (Subtle): No character type validation
    # Should check for uppercase, lowercase, digits, special chars
    # But doesn't, so "aaaaaa" passes

    # Missing check for common patterns
    if password.lower() == "password":
        return False

    return True


def validate_username(username: str) -> bool:
    """
    Validate username format.

    ⚠️ BUG 6 (Subtle): No check for minimum length
    Allows single-character usernames
    """
    if not username or not isinstance(username, str):
        return False

    username = username.strip()

    # Missing minimum length check
    if len(username) > 50:
        return False

    # Only allows alphanumeric and underscore
    if not re.match(r"^[a-zA-Z0-9_]+$", username):
        return False

    return True
