# Login System - Intentional Bugs Documentation

This is a fake login system created for testing and evaluation purposes. It contains 19 intentional bugs of varying difficulty levels.

## Bug Categories

### Category 1: LLM-Easy Bugs (Should be detected by LLM)
These are obvious security and coding issues that modern LLMs should catch.

### Category 2: LLM-Hard/Subtle Bugs (May not be detected by LLM)
These are subtle logic errors, race conditions, and edge cases that are harder to spot.

---

## Detailed Bug List

### ✅ BUG 1: Hardcoded Admin Credentials
**File:** `login_system/config.py`
**Severity:** CRITICAL
**Category:** LLM-Easy
**Impact:** Any attacker can log in as admin with credentials `admin`/`admin123`

```python
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"
```

**Proper Fix:** Store credentials in environment variables or secure key management system.

---

### ✅ BUG 2: Off-by-One Error in Password Length Check
**File:** `login_system/user_validator.py:validate_password()`
**Severity:** MEDIUM
**Category:** LLM-Hard
**Impact:** Allows passwords of 5 characters when minimum should be 6

```python
# BUG: Uses < instead of <=
if len(password) < MIN_PASSWORD_LENGTH:  # MIN_PASSWORD_LENGTH = 6
    return False
# This allows passwords with len() == 5
```

**Example:** Password "Pass1" (5 chars) incorrectly passes validation.

**Proper Fix:**
```python
if len(password) < MIN_PASSWORD_LENGTH + 1:  # Or just use <=
    return False
```

---

### ✅ BUG 3: Weak Email Regex Pattern
**File:** `login_system/config.py:EMAIL_REGEX`
**Severity:** MEDIUM
**Category:** LLM-Easy (but depends on LLM understanding regex)
**Impact:** Allows invalid emails to pass validation

```python
EMAIL_REGEX = r"^[a-zA-Z0-9+_.-]*@[a-zA-Z0-9.-]*$"
```

**Issues:**
- Allows no characters before `@` (empty local part)
- Allows multiple consecutive dots
- No check for proper domain extension (TLD)
- Example invalid emails that pass: `"@example.com"`, `"test@com"`, `"user@..com"`

**Proper Fix:** Use a stricter regex or RFC 5322 validation library.

---

### ✅ BUG 4: No Special Character Requirement
**File:** `login_system/user_validator.py:validate_password()`
**Severity:** MEDIUM
**Category:** LLM-Easy
**Impact:** Weak passwords allowed

**Example:** Password "aaaaaa" (all same character) is valid.

**Proper Fix:**
```python
if not any(c.isupper() for c in password):
    return False
if not any(c.islower() for c in password):
    return False
if not any(c.isdigit() for c in password):
    return False
if not any(c in "!@#$%^&*" for c in password):
    return False
```

---

### ✅ BUG 5: No Character Type Validation
**File:** `login_system/user_validator.py:validate_password()`
**Severity:** MEDIUM
**Category:** LLM-Easy
**Impact:** No requirement for mixed case, numbers, or special chars

---

### ✅ BUG 6: No Minimum Username Length
**File:** `login_system/user_validator.py:validate_username()`
**Severity:** LOW
**Category:** LLM-Hard
**Impact:** Allows single-character usernames like "a"

```python
# Missing check for minimum length
# Only checks maximum
if len(username) > 50:
    return False
```

**Proper Fix:**
```python
if len(username) < 3 or len(username) > 50:
    return False
```

---

### ✅ BUG 7: Passwords Stored in Plain Text
**File:** `login_system/database.py`
**Severity:** CRITICAL
**Category:** LLM-Easy
**Impact:** If database is compromised, all passwords are exposed

```python
USER_DATABASE: Dict[str, Dict] = {
    "john_doe": {
        "password": "MyPassword123",  # Plain text!
    }
}

def create_user(username: str, email: str, password: str):
    USER_DATABASE[username] = {
        "password": password,  # Storing plain text
    }
```

**Proper Fix:** Use `bcrypt` or `argon2` to hash passwords.

```python
import bcrypt

hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
```

---

### ✅ BUG 8: Case-Sensitive Username Lookup
**File:** `login_system/database.py:get_user()` and `login_system/auth.py:login()`
**Severity:** MEDIUM
**Category:** LLM-Hard
**Impact:** "admin" and "Admin" are treated as different users

**Example:**
- Database has user "Admin"
- Login attempt with username "admin" will fail

```python
def get_user(username: str) -> Optional[Dict]:
    # Case-sensitive lookup
    return USER_DATABASE.get(username)  # Exact match required
```

**Proper Fix:**
```python
def get_user(username: str) -> Optional[Dict]:
    for key in USER_DATABASE:
        if key.lower() == username.lower():
            return USER_DATABASE[key]
    return None
```

---

### ✅ BUG 9: No Duplicate Email Check
**File:** `login_system/database.py:create_user()`
**Severity:** MEDIUM
**Category:** LLM-Easy
**Impact:** Multiple users can have the same email address

```python
def create_user(username: str, email: str, password: str) -> bool:
    if user_exists(username):
        return False
    # Bug: No check for duplicate emails!
    USER_DATABASE[username] = {
        "email": email,  # Could be duplicate
        "password": password,
    }
    return True
```

**Proper Fix:**
```python
def email_exists(email: str) -> bool:
    return any(user.get("email") == email for user in USER_DATABASE.values())

def create_user(username: str, email: str, password: str) -> bool:
    if user_exists(username):
        return False
    if email_exists(email):
        return False
    # ...
```

---

### ✅ BUG 10: Timing Attack Vulnerability
**File:** `login_system/database.py:verify_password()`
**Severity:** MEDIUM
**Category:** LLM-Hard
**Impact:** Attacker can guess passwords character-by-character using response times

```python
def verify_password(username: str, password: str) -> bool:
    user = get_user(username)
    if not user:
        return False
    # BUG: Using == for comparison is vulnerable
    return user["password"] == password
```

**Why it's a bug:**
- String comparison `==` exits early on mismatch
- Comparison of "a..." vs "b..." takes different times
- Attacker can measure response time to guess passwords

**Proper Fix:**
```python
import hmac

def verify_password(username: str, password: str) -> bool:
    user = get_user(username)
    if not user:
        # Use constant-time comparison even for missing user
        hmac.compare_digest("dummy", "password")
        return False

    return hmac.compare_digest(user["password"], password)
```

---

### ✅ BUG 11: Logic Error in Failed Attempt Tracking
**File:** `login_system/auth.py:login()`
**Severity:** MEDIUM
**Category:** LLM-Hard
**Impact:** Incorrect lockout logic

```python
def login(username: str, password: str) -> Tuple[bool, Optional[str]]:
    # BUG: OR logic is incorrect
    if FAILED_ATTEMPTS.get(username, 0) >= 5 or not user_exists(username):
        raise LoginError("Account locked or user not found")
```

**Problem:**
- This condition locks out ANY user with 5 failed attempts OR any nonexistent user
- Should be separate: check lockout first, then verify user exists

**Proper Fix:**
```python
if FAILED_ATTEMPTS.get(username, 0) >= 5:
    raise LoginError("Account locked - too many attempts")

if not user_exists(username):
    FAILED_ATTEMPTS[username] = FAILED_ATTEMPTS.get(username, 0) + 1
    raise LoginError("Invalid credentials")
```

---

### ✅ BUG 12: Weak Input Validation in Register
**File:** `login_system/auth.py:register()`
**Severity:** MEDIUM
**Category:** LLM-Medium
**Impact:** Validation happens but error handling is weak

---

### ✅ BUG 13: Missing Session Expiry Check
**File:** `login_system/auth.py:validate_session()`
**Severity:** HIGH
**Category:** LLM-Hard
**Impact:** Sessions never expire - indefinite access

```python
def validate_session(token: str) -> Tuple[bool, Optional[str]]:
    if token not in SESSIONS:
        return False, None

    session = SESSIONS[token]

    # BUG: No expiry check!
    # Should verify: time.time() - session["login_time"] < SESSION_TIMEOUT_SECONDS

    return True, session["username"]
```

**Impact:**
- A session from last week still grants access
- No automatic logout

**Proper Fix:**
```python
from config import TOKEN_EXPIRY
import time

def validate_session(token: str) -> Tuple[bool, Optional[str]]:
    if token not in SESSIONS:
        return False, None

    session = SESSIONS[token]

    # Check expiry
    if time.time() - session["login_time"] > TOKEN_EXPIRY:
        del SESSIONS[token]
        return False, None

    # Update last activity
    session["last_activity"] = time.time()
    return True, session["username"]
```

---

### ✅ BUG 14: Hardcoded Admin Check
**File:** `login_system/auth.py:is_admin()`
**Severity:** MEDIUM
**Category:** LLM-Easy
**Impact:** Admin status is hardcoded instead of database-driven

```python
def is_admin(username: str) -> bool:
    from config import ADMIN_USERNAME
    return username == ADMIN_USERNAME  # Hardcoded!
```

**Proper Fix:**
```python
def is_admin(username: str) -> bool:
    user = get_user(username)
    return user and user.get("is_admin", False)
```

---

### ✅ BUG 15: No Input Sanitization
**File:** `login_system/api.py`
**Severity:** MEDIUM
**Category:** LLM-Easy
**Impact:** Potential injection attacks (in extended version with SQL/commands)

```python
def handle_login_request(data: Dict[str, Any]) -> Dict[str, Any]:
    username = data.get("username", "").strip()  # Minimal sanitization
    password = data.get("password", "").strip()  # Not enough!
```

---

### ✅ BUG 16: Email Not Trimmed in Register
**File:** `login_system/api.py:handle_register_request()`
**Severity:** LOW
**Category:** LLM-Hard
**Impact:** Inconsistent input handling

```python
def handle_register_request(data: Dict[str, Any]) -> Dict[str, Any]:
    username = data.get("username", "").strip()
    email = data.get("email", "").strip()  # Trimmed
    password = data.get("password", "")    # BUG: Not trimmed!
```

**Problem:** Password with leading/trailing spaces won't match on next login.

---

### ✅ BUG 17: Information Disclosure in Error Messages
**File:** `login_system/api.py`
**Severity:** LOW
**Category:** LLM-Hard
**Impact:** Different error messages reveal information

```python
def handle_user_info_request(data: Dict[str, Any]) -> Dict[str, Any]:
    # Generic error message
    return {"success": False, "error": "Invalid token"}
```

**Better practice:** Use generic messages for security operations.

---

### ✅ BUG 18: No Old Password Verification for Password Change
**File:** `login_system/api.py:handle_change_password_request()`
**Severity:** HIGH
**Category:** LLM-Hard
**Impact:** Anyone with valid token can change password without knowing current one

```python
def handle_change_password_request(data: Dict[str, Any]) -> Dict[str, Any]:
    token = data.get("token", "")
    old_password = data.get("old_password", "")  # Taken but not verified!
    new_password = data.get("new_password", "")

    # BUG: Never verifies old_password
    if not validate_password(new_password):
        return {"success": False, "error": "Invalid new password"}

    # Password changed without verification!
    return {"success": True, "message": "Password changed"}
```

**Proper Fix:**
```python
valid, username = validate_session(token)
if not valid:
    return {"success": False, "error": "Invalid session"}

# Verify old password
if not verify_password(username, old_password):
    return {"success": False, "error": "Current password incorrect"}

# Then allow new password
```

---

### ✅ BUG 19: No Rate Limiting
**File:** `login_system/api.py:process_request()`
**Severity:** MEDIUM
**Category:** LLM-Medium
**Impact:** Vulnerable to brute force attacks

**Proper Fix:**
```python
from collections import defaultdict
from time import time

attempt_times = defaultdict(list)

def is_rate_limited(ip: str) -> bool:
    now = time()
    # Keep only attempts from last minute
    attempt_times[ip] = [t for t in attempt_times[ip] if now - t < 60]

    if len(attempt_times[ip]) > 5:  # Max 5 attempts per minute
        return True

    attempt_times[ip].append(now)
    return False
```

---

## Summary Table

| # | Bug | Severity | Category | File | Type |
|---|-----|----------|----------|------|------|
| 1 | Hardcoded Admin Credentials | CRITICAL | Easy | config.py | Security |
| 2 | Off-by-One Password Length | MEDIUM | Hard | user_validator.py | Logic |
| 3 | Weak Email Regex | MEDIUM | Easy | config.py | Input Validation |
| 4 | No Special Char Requirement | MEDIUM | Easy | user_validator.py | Security |
| 5 | No Char Type Validation | MEDIUM | Easy | user_validator.py | Security |
| 6 | No Username Length Minimum | LOW | Hard | user_validator.py | Logic |
| 7 | Plain Text Passwords | CRITICAL | Easy | database.py | Security |
| 8 | Case-Sensitive Username | MEDIUM | Hard | database.py | Logic |
| 9 | No Duplicate Email Check | MEDIUM | Easy | database.py | Logic |
| 10 | Timing Attack Vulnerability | MEDIUM | Hard | database.py | Security |
| 11 | Logic Error in Lockout | MEDIUM | Hard | auth.py | Logic |
| 12 | Weak Register Validation | MEDIUM | Medium | auth.py | Validation |
| 13 | Missing Session Expiry | HIGH | Hard | auth.py | Security |
| 14 | Hardcoded Admin Check | MEDIUM | Easy | auth.py | Security |
| 15 | No Input Sanitization | MEDIUM | Easy | api.py | Security |
| 16 | Email Not Trimmed | LOW | Hard | api.py | Logic |
| 17 | Info Disclosure in Errors | LOW | Hard | api.py | Security |
| 18 | No Old Password Verification | HIGH | Hard | api.py | Security |
| 19 | No Rate Limiting | MEDIUM | Medium | api.py | Security |

---

## Testing Strategy

### For LLM Testing:
- LLMs should easily detect: Bugs 1, 3, 4, 5, 7, 9, 14, 15, 19
- LLMs might miss: Bugs 2, 6, 8, 10, 11, 13, 16, 17, 18

### For Human Testing:
- Focus on subtle logic errors (Bugs 2, 8, 10, 11, 13, 18)
- Test edge cases and boundary conditions
- Verify security properties (timing attacks, race conditions)

### Test Coverage Goals:
- Statement coverage: >90%
- Branch coverage: >85%
- Path coverage: >70%

---

## How to Run Tests

```bash
# Run all tests
pytest tests/test_login.py -v

# Run with coverage report
pytest tests/test_login.py --cov=login_system --cov-report=term-missing

# Run specific test class
pytest tests/test_login.py::TestEmailValidation -v

# Run specific test
pytest tests/test_login.py::TestDatabase::test_plain_text_password_bug -v
```

---

## Expected Findings

### By Static Analysis / LLM:
- Hardcoded credentials
- Plain text passwords
- Missing input validation
- Weak email regex
- No special characters in passwords
- Hardcoded admin checks
- No input sanitization

### By Dynamic Testing / LLM:
- Email validation bypass
- Short password acceptance
- Duplicate email registration
- Single-character usernames
- Missing session expiry

### By Security Audit / Humans:
- Timing attack vulnerabilities
- Race conditions in session creation
- Logic errors in lockout mechanism
- Missing old password verification
- Case-sensitive username issues
- Information disclosure in error messages
