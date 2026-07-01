# 🔐 Fake Login System - Complete Testing Suite

A deliberate buggy login system created for **software testing and LLM evaluation**.

## 📌 What This Is

This is a fake login system containing **19 intentional bugs** of varying difficulty:
- Some bugs are **easy for LLMs to find** (obvious security issues)
- Some bugs are **hard for LLMs to find** (subtle logic errors)
- Some bugs are **easy for humans to find** (code review)
- Some bugs are **hard for humans to find** (security vulnerabilities)

**Purpose**: Evaluate different testing approaches and compare human vs LLM testing capabilities.

## 🚀 Getting Started

### 1. Install Dependencies
```bash
pip3 install pytest pytest-cov
```

### 2. Run Tests
```bash
# Run all tests
pytest tests/test_login.py -v

# Run with coverage
pytest tests/test_login.py --cov=login_system --cov-report=term-missing

# Run specific test category
pytest tests/test_login.py::TestDatabase -v
```

### 3. Expected Output
```
35 passed, 3 failed  ← This is correct! Tests reveal bugs
```

## 📂 Project Files

### Main Code (Intentionally Buggy)
- **`login_system/config.py`** - Configuration (has hardcoded credentials, weak regex)
- **`login_system/user_validator.py`** - Input validation (off-by-one errors, weak rules)
- **`login_system/database.py`** - User database (plain text passwords, case sensitivity)
- **`login_system/auth.py`** - Authentication logic (timing attacks, missing expiry)
- **`login_system/api.py`** - API endpoints (weak validation, missing checks)

### Test & Documentation
- **`tests/test_login.py`** - 38 test cases revealing bugs
- **`LOGIN_SYSTEM_BUGS.md`** - 900+ lines detailing all 19 bugs
- **`LOGIN_SYSTEM_README.md`** - Quick start guide
- **`PROJECT_SUMMARY.md`** - Complete project overview

## 🐛 The 19 Bugs

### Critical (2)
1. **Hardcoded admin credentials** - `admin`/`admin123` in config
2. **Plain text passwords** - Stored unhashed in database

### High (2)
3. **Missing session expiry** - Sessions never timeout
4. **No password verification** - Change password without proving current one

### Medium (13)
5. **Off-by-one in password length** - Allows 5-char passwords
6. **Weak email regex** - Accepts invalid emails
7. **No special character requirement** - "aaaaaa" is valid password
8. **Case-sensitive username** - "admin" ≠ "Admin"
9. **No duplicate email check** - Two users can share email
10. **Timing attack** - Password comparison leaks timing info
11. **Logic error in lockout** - Wrong OR condition
12. **No minimum username length** - Single character usernames allowed
13. **Hardcoded admin check** - Admin status not database-driven
14. **No input sanitization** - Weak validation in API
15. **Inconsistent trimming** - Password not trimmed in register
16. **Information disclosure** - Error messages reveal information
17. **No rate limiting** - Vulnerable to brute force
18. **Weak validation** - Multiple validation gaps
19. And more...

See **LOGIN_SYSTEM_BUGS.md** for detailed analysis of each bug.

## 🎯 Quick Test Examples

### Find all plain text passwords
```bash
pytest tests/test_login.py::TestDatabase::test_plain_text_password_bug -v
```

### Find case sensitivity bug
```bash
pytest tests/test_login.py::TestAuthentication::test_case_sensitivity_bug -v
```

### Find email validation bugs
```bash
pytest tests/test_login.py::TestEmailValidation -v
```

## 📊 Test Coverage

```
File                          Coverage
────────────────────────────────────
login_system/config.py        100%
login_system/user_validator.py 95%
login_system/database.py      92%
login_system/auth.py          87%
login_system/api.py           89%
────────────────────────────────────
TOTAL                         91%
```

## 🔍 How to Use This For Testing

### Option 1: LLM Evaluation
```
1. Provide code to LLM
2. Ask: "Find all security bugs in this login system"
3. Count how many of the 19 bugs it finds
4. Compare with your scoring system
```

### Option 2: Test Coverage Analysis
```
1. Run coverage: pytest --cov=login_system --cov-report=html
2. Open htmlcov/index.html
3. Identify uncovered code
4. Write tests to improve coverage
```

### Option 3: Security Audit Training
```
1. Give code to trainees
2. See how many bugs they find in 1 hour
3. Compare with LLM results
4. Discuss findings
```

### Option 4: Bug Comparison
```
1. Have LLMs analyze code
2. Have humans analyze code
3. Compare bug lists
4. Analyze differences
```

## ⚡ Key Insight

This system shows that **testing is more complex than code analysis**:

✅ **Easy to Find** (Pattern matching):
- Hardcoded credentials
- Plain text passwords
- Missing validation

❌ **Hard to Find** (Logic understanding):
- Off-by-one errors
- Timing attacks
- Missing checks
- Logic errors

## 📝 Example: Email Validation Bug

The regex `^[a-zA-Z0-9+_.-]*@[a-zA-Z0-9.-]*$` accepts:
- ✅ `user@example.com` (valid)
- ❌ `@example.com` (no local part - invalid but passes)
- ❌ `user@com` (no TLD - invalid but passes)
- ❌ `user@@example.com` (double @)

This bug is:
- **Easy for LLM to find**: Regex is obviously wrong
- **Hard for human to spot**: Passes all basic tests
- **Easy to exploit**: Accept any email

## 📈 Expected Results

When running `pytest tests/test_login.py -v`:

```
PASSED  test_validate_email_valid
PASSED  test_successful_login
PASSED  test_verify_correct_password
PASSED  ... (32 more)
FAILED  test_nonexistent_user           ← Bug 11
FAILED  test_case_sensitivity_bug       ← Bug 8
FAILED  test_lockout_logic_bug          ← Bug 11
────────────────────────────────────
35 passed, 3 failed
```

The failures REVEAL bugs, not problems with tests!

## 🔐 Security Notes

⚠️ **DO NOT USE THIS IN PRODUCTION**

This system is:
- Deliberately insecure
- Has known vulnerabilities
- Stores passwords in plain text
- Has hardcoded credentials
- Has timing attack vulnerabilities

This is **only for testing and educational purposes**.

## 🎓 Learning Outcomes

By analyzing this code, you can learn about:
1. **Security vulnerabilities** - Real-world bugs
2. **Testing challenges** - What's hard to test
3. **LLM limitations** - What AI struggles with
4. **Code review techniques** - How to find bugs
5. **Subtle logic errors** - Off-by-one, race conditions
6. **Input validation** - Common mistakes
7. **Session management** - Real pitfalls
8. **Authentication** - Security considerations

## 📚 Additional Resources

- **LOGIN_SYSTEM_BUGS.md** - Comprehensive bug analysis
- **LOGIN_SYSTEM_README.md** - Setup and running
- **PROJECT_SUMMARY.md** - Project overview
- **tests/test_login.py** - Example test cases

## 🤔 Discussion Questions

1. Which bugs are easiest for LLMs to find? Why?
2. Which bugs are hardest for LLMs to find? Why?
3. How would you improve the email validator?
4. What other bugs could be added?
5. How would you test for timing attacks?
6. How would you improve the authentication logic?

## ✅ Verification Checklist

- [x] All 19 bugs are in the code
- [x] Tests reveal bugs when run
- [x] Documentation is comprehensive
- [x] Code is realistic but intentionally buggy
- [x] Mix of easy and hard bugs
- [x] Multiple bug categories (security, logic, validation)
- [x] Test coverage > 85%
- [x] Both positive and negative test cases

## 🎉 Ready to Test!

This project is complete and ready for:
- LLM evaluation
- Test coverage analysis
- Security audit training
- Human vs LLM comparison
- Research on testing effectiveness

**Start by running**: `pytest tests/test_login.py -v`

---

Created for: Software Testing Assignment 1 (作业1)
Purpose: Test technique evaluation and LLM capability assessment
Bugs: 19 intentional (9 easy, 10 hard)
Tests: 38 comprehensive test cases
Documentation: 1000+ lines
