"""
Login API endpoints (simulated HTTP handlers).
"""
import json
from typing import Dict, Any
from .auth import login, register, logout, get_user_info, validate_session
from .user_validator import validate_email, validate_password, validate_username

# Simulated request handling


def handle_login_request(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Handle login request.

    ⚠️ BUG 15 (Easy to find): No input sanitization
    Input validation is weak, could allow injection attacks in extended version
    """
    username = data.get("username", "").strip()
    password = data.get("password", "").strip()

    if not username or not password:
        return {"success": False, "error": "Missing credentials"}

    try:
        success, token = login(username, password)
        if success:
            return {"success": True, "token": token}
        else:
            return {"success": False, "error": "Invalid credentials"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def handle_register_request(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Handle registration request.

    ⚠️ BUG 15: No input sanitization
    ⚠️ BUG 16 (Subtle): Email not trimmed, could cause issues
    """
    username = data.get("username", "").strip()
    email = data.get("email", "").strip()  # This is good
    password = data.get("password", "")    # BUG 16: Not trimmed!

    if not username or not email or not password:
        return {"success": False, "error": "Missing fields"}

    success, message = register(username, email, password)
    return {"success": success, "message": message}


def handle_logout_request(data: Dict[str, Any]) -> Dict[str, Any]:
    """Handle logout request."""
    token = data.get("token", "")
    if not token:
        return {"success": False, "error": "No token provided"}

    if logout(token):
        return {"success": True, "message": "Logged out"}
    else:
        return {"success": False, "error": "Invalid token"}


def handle_user_info_request(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Get user information.

    ⚠️ BUG 17 (Subtle): Information disclosure
    Error messages reveal whether user exists ("Invalid credentials" vs "User not found")
    """
    token = data.get("token", "")
    if not token:
        return {"success": False, "error": "No token provided"}

    user_info = get_user_info(token)
    if user_info:
        return {"success": True, "data": user_info}
    else:
        # BUG 17: Reveals that token is invalid but doesn't say why
        return {"success": False, "error": "Invalid token"}


def handle_change_password_request(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Change user password.

    ⚠️ BUG 18 (Subtle): No old password verification
    User can change password without proving they know current password
    """
    token = data.get("token", "")
    old_password = data.get("old_password", "")
    new_password = data.get("new_password", "")

    if not token or not new_password:
        return {"success": False, "error": "Missing parameters"}

    valid, username = validate_session(token)
    if not valid:
        return {"success": False, "error": "Invalid session"}

    # BUG 18: No check that old_password matches current password!
    # This is a serious bug - anyone with a valid token can change password
    if not validate_password(new_password):
        return {"success": False, "error": "Invalid new password"}

    # In real system, would update password here
    return {"success": True, "message": "Password changed"}


def process_request(endpoint: str, data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Route requests to appropriate handler.

    ⚠️ BUG 19 (Subtle): No rate limiting
    Could be hammered with requests for brute force
    """
    if endpoint == "/login":
        return handle_login_request(data)
    elif endpoint == "/register":
        return handle_register_request(data)
    elif endpoint == "/logout":
        return handle_logout_request(data)
    elif endpoint == "/user":
        return handle_user_info_request(data)
    elif endpoint == "/change-password":
        return handle_change_password_request(data)
    else:
        return {"success": False, "error": "Unknown endpoint"}
