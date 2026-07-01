"""
Configuration and constants for the login system.
"""

# ⚠️ BUG 1 (Easy to find): Hardcoded admin credentials
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"

# Database configuration
DB_FILE = "users.db"

# Session configuration
SESSION_TIMEOUT_SECONDS = 3600
MAX_LOGIN_ATTEMPTS = 5
LOCKOUT_DURATION_MINUTES = 15

# Password requirements
MIN_PASSWORD_LENGTH = 6  # ⚠️ BUG 2 (Subtle): Should be 8, but this creates a security issue
MAX_PASSWORD_LENGTH = 128

# Email validation regex
# ⚠️ BUG 3 (Subtle): Regex allows invalid emails like "test@com" or "test@@example.com"
EMAIL_REGEX = r"^[a-zA-Z0-9+_.-]*@[a-zA-Z0-9.-]*$"

# Session token configuration
TOKEN_EXPIRY = 3600
TOKEN_LENGTH = 32
