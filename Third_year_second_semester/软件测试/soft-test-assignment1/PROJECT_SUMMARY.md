# Login System Testing Project - Summary

## ✅ Project Complete

I've created a comprehensive fake login system with **19 intentional bugs** for testing and evaluation purposes.

## 📂 Project Structure

```
soft-test-assignment1/
├── login_system/                    # Main login system package
│   ├── __init__.py
│   ├── config.py                    # Configuration (Bug 1, 3)
│   ├── user_validator.py            # Input validation (Bugs 2-6)
│   ├── database.py                  # User database (Bugs 7-10)
│   ├── auth.py                      # Authentication (Bugs 11-14)
│   └── api.py                       # API endpoints (Bugs 15-19)
│
├── tests/
│   ├── test_login.py                # Login system tests (38 tests)
│   └── test_validator.py            # Original validator tests
│
├── LOGIN_SYSTEM_BUGS.md             # Detailed bug documentation (comprehensive)
├── LOGIN_SYSTEM_README.md           # Quick start guide
└── requirements.txt                 # Dependencies

```

## 🐛 Bug Distribution

### By Difficulty Level for LLM:

**Easy to Find (9 bugs)** - Standard security issues LLMs should catch:
- Hardcoded admin credentials
- Plain text password storage
- Weak email regex
- No special character requirement
- Missing input sanitization
- No duplicate email check
- Hardcoded admin check
- No rate limiting
- Missing password validation

**Hard to Find (10 bugs)** - Subtle logic errors that are tricky:
- Off-by-one error in password length
- Case-sensitive username lookups
- Timing attack vulnerability
- Logic error in lockout mechanism
- Missing session expiry checks
- No old password verification
- Inconsistent input trimming
- Information disclosure in errors
- No minimum username length
- Duplicate email bug

### By Severity:

| Severity | Count | Examples |
|----------|-------|----------|
| CRITICAL | 2 | Hardcoded creds, Plain text passwords |
| HIGH | 2 | Missing session expiry, No password verification |
| MEDIUM | 13 | Logic errors, weak validation, timing attacks |
| LOW | 2 | Info disclosure, trimming |

## 🎯 Test Results

```
collected 38 items

✅ 35 tests PASSED
❌ 3 tests FAILED (expected - reveal bugs)

Tests that fail reveal actual bugs:
- test_nonexistent_user: Shows BUG 11 (logic error)
- test_case_sensitivity_bug: Shows BUG 8 (case sensitivity)
- test_lockout_logic_bug: Shows BUG 11 (lockout logic)
```

## 🚀 Quick Start

```bash
# Enter the project directory
cd /root/soft-test-assignment1

# Install dependencies
pip3 install -r requirements.txt

# Run all tests
pytest tests/test_login.py -v

# Run with coverage report
pytest tests/test_login.py --cov=login_system --cov-report=term-missing

# Run specific test
pytest tests/test_login.py::TestDatabase::test_plain_text_password_bug -v
```

## 📋 Bug Summary Table

| # | Bug | Severity | Category | Detection |
|---|-----|----------|----------|-----------|
| 1 | Hardcoded Admin Credentials | CRITICAL | Easy | Static analysis |
| 2 | Off-by-One Password Length | MEDIUM | Hard | Boundary testing |
| 3 | Weak Email Regex | MEDIUM | Easy | Input validation |
| 4 | No Special Char Requirement | MEDIUM | Easy | Security review |
| 5 | No Char Type Validation | MEDIUM | Easy | Security review |
| 6 | No Username Length Minimum | LOW | Hard | Edge case testing |
| 7 | Plain Text Passwords | CRITICAL | Easy | Code review |
| 8 | Case-Sensitive Username | MEDIUM | Hard | User testing |
| 9 | No Duplicate Email Check | MEDIUM | Easy | Logic testing |
| 10 | Timing Attack Vulnerability | MEDIUM | Hard | Security audit |
| 11 | Logic Error in Lockout | MEDIUM | Hard | Logic testing |
| 12 | Weak Register Validation | MEDIUM | Medium | Code review |
| 13 | Missing Session Expiry | HIGH | Hard | Security testing |
| 14 | Hardcoded Admin Check | MEDIUM | Easy | Code review |
| 15 | No Input Sanitization | MEDIUM | Easy | Security review |
| 16 | Email Not Trimmed | LOW | Hard | Edge case testing |
| 17 | Info Disclosure in Errors | LOW | Hard | Security audit |
| 18 | No Old Password Verification | HIGH | Hard | Security testing |
| 19 | No Rate Limiting | MEDIUM | Medium | Security testing |

## 🔍 Key Features to Test

### Input Validation
- ✅ Email format validation
- ✅ Password strength requirements
- ✅ Username format and length
- ✅ Edge cases and boundaries

### Authentication
- ✅ Login with valid/invalid credentials
- ✅ User registration
- ✅ Password verification
- ✅ Account lockout mechanism

### Session Management
- ✅ Session creation and validation
- ✅ Session expiry (or lack thereof)
- ✅ Logout functionality

### Security Issues
- ✅ Password storage method
- ✅ Timing attacks
- ✅ SQL injection vulnerabilities
- ✅ Information disclosure

## 📊 Code Statistics

```
Total Python Files:    5 main modules
Total Lines of Code:   ~550 lines
Test Cases:           38 tests
Bug Documentation:    ~900 lines
```

## 🎓 Usage Scenarios

### 1. **LLM Evaluation**
Provide the code to an LLM and ask it to find all bugs. Compare against the bug list to measure LLM capability.

### 2. **Test Coverage Analysis**
```bash
pytest tests/test_login.py --cov=login_system --cov-report=html
# Open htmlcov/index.html to see coverage gaps
```

### 3. **Security Audit Training**
Use this to train security professionals on finding different types of bugs.

### 4. **Human vs LLM Testing**
Compare bugs found by LLMs vs human testers to understand strengths/weaknesses.

## 📖 Documentation

- **LOGIN_SYSTEM_BUGS.md**: 900+ lines of detailed bug analysis with:
  - Code examples
  - Security implications
  - Proper fixes
  - Testing strategies

- **LOGIN_SYSTEM_README.md**: Quick start guide with:
  - Installation instructions
  - Test running commands
  - File descriptions
  - Expected test results

## 🔐 Security Notes

⚠️ **This code is DELIBERATELY BUGGY for testing purposes**
- Do NOT use in production
- Do NOT store real user data in this system
- This is for educational and testing evaluation only

## 🎯 What Makes These Bugs Effective for Testing

### LLM-Easy Bugs:
- Obvious to static analyzers
- Found by code review
- Include common security mistakes
- Have clear violations of best practices

### LLM-Hard Bugs:
- Require understanding program flow
- Need boundary value testing
- Involve subtle logic errors
- Require security domain knowledge
- Can't be found by simple pattern matching

## 📝 Example Bug Findings

When running tests, you'll see bugs like:

```
❌ test_nonexistent_user
   Shows BUG 11: Logic error allows non-existent users to trigger lockout

❌ test_case_sensitivity_bug
   Shows BUG 8: Username "admin" won't match "Admin" in database

❌ test_lockout_logic_bug
   Shows BUG 11: Wrong condition in lockout check
```

## 🔧 Extending the Project

You can:
1. Add more edge case tests
2. Create additional bugs
3. Build an LLM evaluator on top
4. Add fuzzing tests
5. Implement penetration testing scenarios

## ✨ Highlights

- **19 intentional bugs** covering security, logic, and validation
- **38 comprehensive tests** that reveal bugs during execution
- **Detailed documentation** explaining each bug with fixes
- **Mixed difficulty levels** to challenge both LLMs and humans
- **Production-like code** with realistic patterns but intentional flaws

---

## Quick Test Commands

```bash
# Install dependencies
pip3 install pytest pytest-cov

# Run all tests with summary
pytest tests/test_login.py -v

# Generate coverage report
pytest tests/test_login.py --cov=login_system --cov-report=term-missing

# Run specific test class
pytest tests/test_login.py::TestDatabase -v

# Run with detailed output
pytest tests/test_login.py -vv --tb=long
```

---

For detailed analysis of each bug, see **LOGIN_SYSTEM_BUGS.md**

✅ Project ready for testing and evaluation!
