"""
Simple in-memory database for user credentials.
⚠️ BUG 7 (Easy to find): Passwords stored in plain text
"""
import json
from typing import Optional, Dict

# In-memory user database
# ⚠️ BUG 7 (Easy to find): Plain text password storage - should use bcrypt/argon2
USER_DATABASE: Dict[str, Dict] = {
    "john_doe": {
        "email": "john@example.com",
        "password": "MyPassword123",  # Plain text!
        "created_at": "2024-01-01",
    },
    "jane_smith": {
        "email": "jane@example.com",
        "password": "JanePass456",  # Plain text!
        "created_at": "2024-01-02",
    },
    # ⚠️ BUG 8 (Subtle): Case sensitivity issue
    # "Admin" and "admin" are treated as different users
    "Admin": {
        "email": "admin@example.com",
        "password": "AdminPass789",
        "created_at": "2024-01-03",
    },
}


def get_user(username: str) -> Optional[Dict]:
    """
    Retrieve user from database.

    ⚠️ BUG 8 (Subtle): Case-sensitive lookup
    Searching for "admin" will not find "Admin"
    """
    # This lookup is case-sensitive - bug!
    return USER_DATABASE.get(username)


def user_exists(username: str) -> bool:
    """Check if user exists (case-sensitive)."""
    return username in USER_DATABASE


def create_user(username: str, email: str, password: str) -> bool:
    """
    Create new user.

    ⚠️ BUG 7: Stores password in plain text
    ⚠️ BUG 9 (Subtle): No duplicate email check
    """
    if user_exists(username):
        return False

    # Bug: No check for duplicate emails
    # Two users could have the same email

    USER_DATABASE[username] = {
        "email": email,
        "password": password,  # BUG 7: Plain text
        "created_at": None,
    }
    return True


def verify_password(username: str, password: str) -> bool:
    """
    Verify password for user.

    ⚠️ BUG 10 (Subtle): Timing attack vulnerability
    String comparison is not constant-time, allowing timing attacks
    to guess passwords character by character
    """
    user = get_user(username)
    if not user:
        return False

    # BUG 10: Using == for password comparison is vulnerable to timing attacks
    # Should use hmac.compare_digest() or similar constant-time comparison
    return user["password"] == password


def update_user_email(username: str, new_email: str) -> bool:
    """Update user email."""
    user = get_user(username)
    if not user:
        return False

    user["email"] = new_email
    return True


def delete_user(username: str) -> bool:
    """Delete user from database."""
    if username in USER_DATABASE:
        del USER_DATABASE[username]
        return True
    return False
