"""
白盒测试：validator 模块
将 LLM 生成的测试用例填入下方，或据此格式补充用例后运行：
  pytest tests/ -v
  pytest tests/ --cov=whitebox_target --cov-report=term-missing
"""
import pytest
from whitebox_target.validator import validate_email, validate_phone, clamp, parse_positive_int


# ---------- validate_email ----------
def test_validate_email_valid():
    assert validate_email("a@b.com") is True


def test_validate_email_no_at():
    assert validate_email("invalid") is False


def test_validate_email_empty():
    assert validate_email("") is False


# ---------- validate_phone ----------
def test_validate_phone_valid_11():
    assert validate_phone("13800138000") is True


def test_validate_phone_valid_86():
    assert validate_phone("+86 138 0013 8000") is True


def test_validate_phone_wrong_length():
    assert validate_phone("1380013800") is False


# ---------- clamp ----------
def test_clamp_in_range():
    assert clamp(5.0, 0.0, 10.0) == 5.0


def test_clamp_below_min():
    assert clamp(-1.0, 0.0, 10.0) == 0.0


def test_clamp_above_max():
    assert clamp(15.0, 0.0, 10.0) == 10.0


def test_clamp_invalid_range():
    with pytest.raises(ValueError, match="min_val must be <= max_val"):
        clamp(5.0, 10.0, 0.0)


# ---------- parse_positive_int ----------
def test_parse_positive_int_valid():
    assert parse_positive_int("42") == 42


def test_parse_positive_int_zero():
    assert parse_positive_int("0") is None


def test_parse_positive_int_negative():
    assert parse_positive_int("-1") is None


def test_parse_positive_int_invalid():
    assert parse_positive_int("abc") is None
