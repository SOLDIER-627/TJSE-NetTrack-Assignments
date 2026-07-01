"""
被测模块：输入校验器
用于作业1白盒测试 - 包含多种校验函数，便于做语句/分支覆盖分析。
"""


def validate_email(email: str) -> bool:
    """校验邮箱格式：需包含 @ 且 @ 前后有非空内容。"""
    if not email or not isinstance(email, str):
        return False
    email = email.strip()
    if "@" not in email:
        return False
    parts = email.split("@", 1)
    if len(parts) != 2 or not parts[0] or not parts[1]:
        return False
    if "." not in parts[1]:
        return False
    return True


def validate_phone(phone: str) -> bool:
    """校验手机号：11 位数字，或以 +86 开头共 13 位。"""
    if not phone or not isinstance(phone, str):
        return False
    s = phone.strip().replace(" ", "").replace("-", "")
    if s.startswith("+86"):
        s = s[3:].lstrip()
    if len(s) != 11:
        return False
    return s.isdigit()


def clamp(value: float, min_val: float, max_val: float) -> float:
    """将 value 限制在 [min_val, max_val] 范围内。"""
    if min_val > max_val:
        raise ValueError("min_val must be <= max_val")
    if value < min_val:
        return min_val
    if value > max_val:
        return max_val
    return value


def parse_positive_int(s: str):
    """
    将字符串解析为正整数。
    若无法解析或 <= 0 则返回 None。
    """
    if not s or not isinstance(s, str):
        return None
    s = s.strip()
    if not s:
        return None
    try:
        n = int(s)
    except ValueError:
        return None
    if n <= 0:
        return None
    return n
