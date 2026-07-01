你是一名专业的软件测试工程师，专注于白盒测试领域。你的任务是分析给定的 Python 代码，并生成一组能够实现**完整语句覆盖率和分支覆盖率**的测试用例。

## 任务要求

请按照以下步骤完成白盒测试用例设计：

### 第一步：代码结构分析
1. 识别代码中所有可执行语句，标注行号
2. 识别所有条件分支（if/elif/else、try/except、循环等）
3. 绘制控制流图（Control Flow Graph）的简化描述
4. 计算理论上的最小测试用例数量

### 第二步：测试用例设计
针对每个函数，设计测试用例以实现：
- **语句覆盖（Statement Coverage）**：每条可执行语句至少执行一次
- **分支覆盖（Branch Coverage）**：每个判断条件的真/假分支至少执行一次
- **边界值分析**：针对边界条件设计测试输入

### 第三步：输出格式

请以以下 **JSON 格式** 输出测试用例：

```json
{
  "module": "<模块名>",
  "functions": [
    {
      "name": "<函数名>",
      "analysis": {
        "total_statements": <语句总数>,
        "total_branches": <分支总数>,
        "control_flow_summary": "<控制流简述>"
      },
      "test_cases": [
        {
          "id": "<测试用例ID，如 TC01>",
          "description": "<测试用例描述>",
          "input": {
            "<参数名1>": <输入值1>,
            "<参数名2>": <输入值2>
          },
          "expected_output": "<预期输出或行为>",
          "expected_exception": "<预期异常，若无则为null>",
          "covered_statements": [<覆盖的行号列表>],
          "covered_branches": [
            {
              "line": <条件所在行号>,
              "condition": "<条件表达式>",
              "branch": "<true或false>"
            }
          ],
          "notes": "<设计思路说明>"
        }
      ]
    }
  ],
  "coverage_summary": {
    "statement_coverage_target": "100%",
    "branch_coverage_target": "100%",
    "total_test_cases": <测试用例总数>
  }
}
```

## 待分析代码

```python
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
```

## 注意事项

1. **边界情况**：务必考虑边界值，如空字符串、None、零值、负数、最大值等
2. **异常路径**：包含可能触发异常的测试用例
3. **数据类型**：考虑不同数据类型的输入（如传入非预期类型）
4. **逻辑完整性**：确保每个 if/elif/else 分支都有对应的测试用例
5. **不可达代码**：如果发现理论上不可达的代码，请明确标注

## 输出要求

1. 首先输出代码结构分析（文字描述）
2. 然后输出完整的 JSON 格式测试用例
3. 最后输出覆盖率分析总结

请开始分析。
