"""
白盒测试：validator 模块 - LLM生成测试用例
运行: pytest tests/test_validator_llm.py -v --cov=whitebox_target --cov-report=term-missing
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
from whitebox_target.validator import validate_email, validate_phone, clamp, parse_positive_int


# ========== validate_email ==========
class TestValidateEmail:
    @pytest.mark.parametrize("email,expected", [
        ("user@example.com", True),       # 有效邮箱
        ("  user@example.com  ", True),   # 带空格
        ("", False),                       # 空字符串
        (None, False),                     # None
        (123, False),                      # 非字符串
        ("userexample.com", False),        # 缺少@
        ("@example.com", False),           # 缺少本地部分
        ("user@", False),                  # 缺少域名
        ("user@examplecom", False),        # 域名缺少点
    ])
    def test_validate_email(self, email, expected):
        assert validate_email(email) == expected


# ========== validate_phone ==========
class TestValidatePhone:
    @pytest.mark.parametrize("phone,expected", [
        ("13800138000", True),             # 有效11位
        ("+8613800138000", True),          # +86前缀
        ("+86 138-0013-8000", True),       # 带空格横线
        ("", False),                       # 空字符串
        (None, False),                     # None
        (13800138000, False),              # 整数类型
        ("1380013800", False),             # 10位
        ("1380013800a", False),            # 含非数字
    ])
    def test_validate_phone(self, phone, expected):
        assert validate_phone(phone) == expected


# ========== clamp ==========
class TestClamp:
    @pytest.mark.parametrize("value,min_val,max_val,expected,exception", [
        (5.0, 0.0, 10.0, 5.0, None),       # 在范围内
        (-5.0, 0.0, 10.0, 0.0, None),      # 小于最小值
        (15.0, 0.0, 10.0, 10.0, None),     # 大于最大值
        (0.0, 0.0, 10.0, 0.0, None),       # 等于最小值
        (10.0, 0.0, 10.0, 10.0, None),     # 等于最大值
        (-5.0, -10.0, -1.0, -5.0, None),   # 负数范围
        (5.0, 10.0, 0.0, None, ValueError), # 无效范围
    ])
    def test_clamp(self, value, min_val, max_val, expected, exception):
        if exception:
            with pytest.raises(exception):
                clamp(value, min_val, max_val)
        else:
            assert clamp(value, min_val, max_val) == expected


# ========== parse_positive_int ==========
class TestParsePositiveInt:
    @pytest.mark.parametrize("s,expected", [
        ("42", 42),                        # 有效正整数
        ("  42  ", 42),                    # 带空格
        ("1", 1),                          # 最小正整数
        ("2147483647", 2147483647),        # 最大整数
        ("", None),                        # 空字符串
        (None, None),                      # None
        (42, None),                        # 整数类型
        ("   ", None),                     # 纯空格
        ("abc", None),                     # 非数字
        ("3.14", None),                    # 浮点数
        ("0", None),                       # 零
        ("-5", None),                      # 负数
    ])
    def test_parse_positive_int(self, s, expected):
        assert parse_positive_int(s) == expected
