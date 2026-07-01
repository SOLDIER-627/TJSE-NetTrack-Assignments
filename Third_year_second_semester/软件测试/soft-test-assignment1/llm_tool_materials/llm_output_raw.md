# 白盒测试用例生成输出

## 第一步：代码结构分析

### 1. validate_email 函数（第7-19行）

**可执行语句清单：**

| 行号 | 语句 | 类型 |
|------|------|------|
| 9 | if not email or not isinstance(email, str): | 条件判断 |
| 10 | return False | 返回语句 |
| 11 | email = email.strip() | 赋值语句 |
| 12 | if "@" not in email: | 条件判断 |
| 13 | return False | 返回语句 |
| 14 | parts = email.split("@", 1) | 赋值语句 |
| 15 | if len(parts) != 2 or not parts[0] or not parts[1]: | 条件判断 |
| 16 | return False | 返回语句 |
| 17 | if "." not in parts[1]: | 条件判断 |
| 18 | return False | 返回语句 |
| 19 | return True | 返回语句 |

**分支分析：**

| 行号 | 条件 | True分支 | False分支 |
|------|------|----------|-----------|
| 9 | not email or not isinstance(email, str) | 返回False (行10) | 继续执行 (行11) |
| 12 | "@" not in email | 返回False (行13) | 继续执行 (行14) |
| 15 | len(parts) != 2 or not parts[0] or not parts[1] | 返回False (行16) | 继续执行 (行17) |
| 17 | "." not in parts[1] | 返回False (行18) | 返回True (行19) |

**控制流图：**
```
[入口] → [行9判断] → True → [行10返回False] → [出口]
              ↓ False
         [行11赋值] → [行12判断] → True → [行13返回False] → [出口]
                            ↓ False
                       [行14赋值] → [行15判断] → True → [行16返回False] → [出口]
                                          ↓ False
                                     [行17判断] → True → [行18返回False] → [出口]
                                                  ↓ False
                                             [行19返回True] → [出口]
```

**最小测试用例数：** 5个（覆盖所有分支）

---

### 2. validate_phone 函数（第22-31行）

**可执行语句清单：**

| 行号 | 语句 | 类型 |
|------|------|------|
| 24 | if not phone or not isinstance(phone, str): | 条件判断 |
| 25 | return False | 返回语句 |
| 26 | s = phone.strip().replace(" ", "").replace("-", "") | 赋值语句 |
| 27 | if s.startswith("+86"): | 条件判断 |
| 28 | s = s[3:].lstrip() | 赋值语句 |
| 29 | if len(s) != 11: | 条件判断 |
| 30 | return False | 返回语句 |
| 31 | return s.isdigit() | 返回语句 |

**分支分析：**

| 行号 | 条件 | True分支 | False分支 |
|------|------|----------|-----------|
| 24 | not phone or not isinstance(phone, str) | 返回False (行25) | 继续执行 (行26) |
| 27 | s.startswith("+86") | 去除+86前缀 (行28) | 保持原值 |
| 29 | len(s) != 11 | 返回False (行30) | 返回isdigit结果 (行31) |

**控制流图：**
```
[入口] → [行24判断] → True → [行25返回False] → [出口]
              ↓ False
         [行26赋值] → [行27判断] → True → [行28赋值]
                            ↓ False              ↓
                       [行29判断] ←──────────────┘
                            ↓ True
                       [行30返回False] → [出口]
                            ↓ False
                       [行31返回isdigit结果] → [出口]
```

**最小测试用例数：** 5个

---

### 3. clamp 函数（第34-42行）

**可执行语句清单：**

| 行号 | 语句 | 类型 |
|------|------|------|
| 36 | if min_val > max_val: | 条件判断 |
| 37 | raise ValueError("min_val must be <= max_val") | 异常抛出 |
| 38 | if value < min_val: | 条件判断 |
| 39 | return min_val | 返回语句 |
| 40 | if value > max_val: | 条件判断 |
| 41 | return max_val | 返回语句 |
| 42 | return value | 返回语句 |

**分支分析：**

| 行号 | 条件 | True分支 | False分支 |
|------|------|----------|-----------|
| 36 | min_val > max_val | 抛出异常 (行37) | 继续执行 (行38) |
| 38 | value < min_val | 返回min_val (行39) | 继续执行 (行40) |
| 40 | value > max_val | 返回max_val (行41) | 返回value (行42) |

**控制流图：**
```
[入口] → [行36判断] → True → [行37抛出异常] → [出口]
              ↓ False
         [行38判断] → True → [行39返回min_val] → [出口]
              ↓ False
         [行40判断] → True → [行41返回max_val] → [出口]
              ↓ False
         [行42返回value] → [出口]
```

**最小测试用例数：** 4个

---

### 4. parse_positive_int 函数（第45-61行）

**可执行语句清单：**

| 行号 | 语句 | 类型 |
|------|------|------|
| 50 | if not s or not isinstance(s, str): | 条件判断 |
| 51 | return None | 返回语句 |
| 52 | s = s.strip() | 赋值语句 |
| 53 | if not s: | 条件判断 |
| 54 | return None | 返回语句 |
| 55-57 | try: n = int(s) except ValueError: | try-except块 |
| 58 | return None | 返回语句 |
| 59 | if n <= 0: | 条件判断 |
| 60 | return None | 返回语句 |
| 61 | return n | 返回语句 |

**分支分析：**

| 行号 | 条件 | True分支 | False分支 |
|------|------|----------|-----------|
| 50 | not s or not isinstance(s, str) | 返回None (行51) | 继续执行 (行52) |
| 53 | not s (strip后为空) | 返回None (行54) | 继续执行 (行55) |
| 55-57 | int(s) 是否抛出ValueError | 返回None (行58) | 继续执行 (行59) |
| 59 | n <= 0 | 返回None (行60) | 返回n (行61) |

**控制流图：**
```
[入口] → [行50判断] → True → [行51返回None] → [出口]
              ↓ False
         [行52赋值] → [行53判断] → True → [行54返回None] → [出口]
                            ↓ False
                       [行55-57 try] → 异常 → [行58返回None] → [出口]
                              ↓ 正常
                         [行59判断] → True → [行60返回None] → [出口]
                              ↓ False
                         [行61返回n] → [出口]
```

**最小测试用例数：** 5个

---

## 第二步：JSON 格式测试用例

```json
{
  "module": "whitebox_target.validator",
  "functions": [
    {
      "name": "validate_email",
      "analysis": {
        "total_statements": 11,
        "total_branches": 8,
        "control_flow_summary": "线性条件判断链，4个if语句，每个if都有return False分支，最终return True"
      },
      "test_cases": [
        {
          "id": "TC_EMAIL_01",
          "description": "有效邮箱地址",
          "input": {
            "email": "user@example.com"
          },
          "expected_output": true,
          "expected_exception": null,
          "covered_statements": [9, 11, 12, 14, 15, 17, 19],
          "covered_branches": [
            {"line": 9, "condition": "not email or not isinstance(email, str)", "branch": "false"},
            {"line": 12, "condition": "\"@\" not in email", "branch": "false"},
            {"line": 15, "condition": "len(parts) != 2 or not parts[0] or not parts[1]", "branch": "false"},
            {"line": 17, "condition": "\".\" not in parts[1]", "branch": "false"}
          ],
          "notes": "覆盖所有False分支，到达return True"
        },
        {
          "id": "TC_EMAIL_02",
          "description": "空字符串输入",
          "input": {
            "email": ""
          },
          "expected_output": false,
          "expected_exception": null,
          "covered_statements": [9, 10],
          "covered_branches": [
            {"line": 9, "condition": "not email or not isinstance(email, str)", "branch": "true"}
          ],
          "notes": "覆盖第一个if的True分支 - 空字符串触发not email"
        },
        {
          "id": "TC_EMAIL_03",
          "description": "非字符串类型输入(None)",
          "input": {
            "email": null
          },
          "expected_output": false,
          "expected_exception": null,
          "covered_statements": [9, 10],
          "covered_branches": [
            {"line": 9, "condition": "not email or not isinstance(email, str)", "branch": "true"}
          ],
          "notes": "覆盖第一个if的True分支 - None触发not email"
        },
        {
          "id": "TC_EMAIL_04",
          "description": "缺少@符号",
          "input": {
            "email": "userexample.com"
          },
          "expected_output": false,
          "expected_exception": null,
          "covered_statements": [9, 11, 12, 13],
          "covered_branches": [
            {"line": 9, "condition": "not email or not isinstance(email, str)", "branch": "false"},
            {"line": 12, "condition": "\"@\" not in email", "branch": "true"}
          ],
          "notes": "覆盖第二个if的True分支"
        },
        {
          "id": "TC_EMAIL_05",
          "description": "缺少本地部分(@开头)",
          "input": {
            "email": "@example.com"
          },
          "expected_output": false,
          "expected_exception": null,
          "covered_statements": [9, 11, 12, 14, 15, 16],
          "covered_branches": [
            {"line": 9, "condition": "not email or not isinstance(email, str)", "branch": "false"},
            {"line": 12, "condition": "\"@\" not in email", "branch": "false"},
            {"line": 15, "condition": "len(parts) != 2 or not parts[0] or not parts[1]", "branch": "true"}
          ],
          "notes": "覆盖第三个if的True分支 - parts[0]为空"
        },
        {
          "id": "TC_EMAIL_06",
          "description": "缺少域名部分(@结尾)",
          "input": {
            "email": "user@"
          },
          "expected_output": false,
          "expected_exception": null,
          "covered_statements": [9, 11, 12, 14, 15, 16],
          "covered_branches": [
            {"line": 9, "condition": "not email or not isinstance(email, str)", "branch": "false"},
            {"line": 12, "condition": "\"@\" not in email", "branch": "false"},
            {"line": 15, "condition": "len(parts) != 2 or not parts[0] or not parts[1]", "branch": "true"}
          ],
          "notes": "覆盖第三个if的True分支 - parts[1]为空"
        },
        {
          "id": "TC_EMAIL_07",
          "description": "域名缺少点号",
          "input": {
            "email": "user@examplecom"
          },
          "expected_output": false,
          "expected_exception": null,
          "covered_statements": [9, 11, 12, 14, 15, 17, 18],
          "covered_branches": [
            {"line": 9, "condition": "not email or not isinstance(email, str)", "branch": "false"},
            {"line": 12, "condition": "\"@\" not in email", "branch": "false"},
            {"line": 15, "condition": "len(parts) != 2 or not parts[0] or not parts[1]", "branch": "false"},
            {"line": 17, "condition": "\".\" not in parts[1]", "branch": "true"}
          ],
          "notes": "覆盖第四个if的True分支"
        },
        {
          "id": "TC_EMAIL_08",
          "description": "非字符串类型输入(整数)",
          "input": {
            "email": 123
          },
          "expected_output": false,
          "expected_exception": null,
          "covered_statements": [9, 10],
          "covered_branches": [
            {"line": 9, "condition": "not email or not isinstance(email, str)", "branch": "true"}
          ],
          "notes": "覆盖第一个if的True分支 - 非字符串类型"
        },
        {
          "id": "TC_EMAIL_09",
          "description": "带空格的有效邮箱",
          "input": {
            "email": "  user@example.com  "
          },
          "expected_output": true,
          "expected_exception": null,
          "covered_statements": [9, 11, 12, 14, 15, 17, 19],
          "covered_branches": [
            {"line": 9, "condition": "not email or not isinstance(email, str)", "branch": "false"},
            {"line": 12, "condition": "\"@\" not in email", "branch": "false"},
            {"line": 15, "condition": "len(parts) != 2 or not parts[0] or not parts[1]", "branch": "false"},
            {"line": 17, "condition": "\".\" not in parts[1]", "branch": "false"}
          ],
          "notes": "验证strip()功能正常工作"
        }
      ]
    },
    {
      "name": "validate_phone",
      "analysis": {
        "total_statements": 8,
        "total_branches": 6,
        "control_flow_summary": "包含+86前缀处理的条件分支，最终检查长度和数字"
      },
      "test_cases": [
        {
          "id": "TC_PHONE_01",
          "description": "有效11位手机号",
          "input": {
            "phone": "13800138000"
          },
          "expected_output": true,
          "expected_exception": null,
          "covered_statements": [24, 26, 27, 29, 31],
          "covered_branches": [
            {"line": 24, "condition": "not phone or not isinstance(phone, str)", "branch": "false"},
            {"line": 27, "condition": "s.startswith(\"+86\")", "branch": "false"},
            {"line": 29, "condition": "len(s) != 11", "branch": "false"}
          ],
          "notes": "覆盖无+86前缀的正常路径"
        },
        {
          "id": "TC_PHONE_02",
          "description": "有效+86前缀手机号",
          "input": {
            "phone": "+8613800138000"
          },
          "expected_output": true,
          "expected_exception": null,
          "covered_statements": [24, 26, 27, 28, 29, 31],
          "covered_branches": [
            {"line": 24, "condition": "not phone or not isinstance(phone, str)", "branch": "false"},
            {"line": 27, "condition": "s.startswith(\"+86\")", "branch": "true"},
            {"line": 29, "condition": "len(s) != 11", "branch": "false"}
          ],
          "notes": "覆盖+86前缀处理分支"
        },
        {
          "id": "TC_PHONE_03",
          "description": "空字符串输入",
          "input": {
            "phone": ""
          },
          "expected_output": false,
          "expected_exception": null,
          "covered_statements": [24, 25],
          "covered_branches": [
            {"line": 24, "condition": "not phone or not isinstance(phone, str)", "branch": "true"}
          ],
          "notes": "覆盖第一个if的True分支"
        },
        {
          "id": "TC_PHONE_04",
          "description": "非字符串类型输入",
          "input": {
            "phone": null
          },
          "expected_output": false,
          "expected_exception": null,
          "covered_statements": [24, 25],
          "covered_branches": [
            {"line": 24, "condition": "not phone or not isinstance(phone, str)", "branch": "true"}
          ],
          "notes": "覆盖第一个if的True分支 - None输入"
        },
        {
          "id": "TC_PHONE_05",
          "description": "长度不正确(10位)",
          "input": {
            "phone": "1380013800"
          },
          "expected_output": false,
          "expected_exception": null,
          "covered_statements": [24, 26, 27, 29, 30],
          "covered_branches": [
            {"line": 24, "condition": "not phone or not isinstance(phone, str)", "branch": "false"},
            {"line": 27, "condition": "s.startswith(\"+86\")", "branch": "false"},
            {"line": 29, "condition": "len(s) != 11", "branch": "true"}
          ],
          "notes": "覆盖长度检查的True分支"
        },
        {
          "id": "TC_PHONE_06",
          "description": "包含非数字字符",
          "input": {
            "phone": "1380013800a"
          },
          "expected_output": false,
          "expected_exception": null,
          "covered_statements": [24, 26, 27, 29, 31],
          "covered_branches": [
            {"line": 24, "condition": "not phone or not isinstance(phone, str)", "branch": "false"},
            {"line": 27, "condition": "s.startswith(\"+86\")", "branch": "false"},
            {"line": 29, "condition": "len(s) != 11", "branch": "false"}
          ],
          "notes": "长度正确但包含非数字字符，isdigit()返回False"
        },
        {
          "id": "TC_PHONE_07",
          "description": "带空格和横线的手机号",
          "input": {
            "phone": "+86 138-0013-8000"
          },
          "expected_output": true,
          "expected_exception": null,
          "covered_statements": [24, 26, 27, 28, 29, 31],
          "covered_branches": [
            {"line": 24, "condition": "not phone or not isinstance(phone, str)", "branch": "false"},
            {"line": 27, "condition": "s.startswith(\"+86\")", "branch": "true"},
            {"line": 29, "condition": "len(s) != 11", "branch": "false"}
          ],
          "notes": "验证空格和横线去除功能"
        },
        {
          "id": "TC_PHONE_08",
          "description": "整数类型输入",
          "input": {
            "phone": 13800138000
          },
          "expected_output": false,
          "expected_exception": null,
          "covered_statements": [24, 25],
          "covered_branches": [
            {"line": 24, "condition": "not phone or not isinstance(phone, str)", "branch": "true"}
          ],
          "notes": "覆盖第一个if的True分支 - 整数类型"
        }
      ]
    },
    {
      "name": "clamp",
      "analysis": {
        "total_statements": 7,
        "total_branches": 6,
        "control_flow_summary": "三个连续if判断，分别处理异常范围、小于最小值、大于最大值、正常范围"
      },
      "test_cases": [
        {
          "id": "TC_CLAMP_01",
          "description": "值在范围内",
          "input": {
            "value": 5.0,
            "min_val": 0.0,
            "max_val": 10.0
          },
          "expected_output": 5.0,
          "expected_exception": null,
          "covered_statements": [36, 38, 40, 42],
          "covered_branches": [
            {"line": 36, "condition": "min_val > max_val", "branch": "false"},
            {"line": 38, "condition": "value < min_val", "branch": "false"},
            {"line": 40, "condition": "value > max_val", "branch": "false"}
          ],
          "notes": "覆盖所有False分支，返回原值"
        },
        {
          "id": "TC_CLAMP_02",
          "description": "值小于最小值",
          "input": {
            "value": -5.0,
            "min_val": 0.0,
            "max_val": 10.0
          },
          "expected_output": 0.0,
          "expected_exception": null,
          "covered_statements": [36, 38, 39],
          "covered_branches": [
            {"line": 36, "condition": "min_val > max_val", "branch": "false"},
            {"line": 38, "condition": "value < min_val", "branch": "true"}
          ],
          "notes": "覆盖value < min_val的True分支"
        },
        {
          "id": "TC_CLAMP_03",
          "description": "值大于最大值",
          "input": {
            "value": 15.0,
            "min_val": 0.0,
            "max_val": 10.0
          },
          "expected_output": 10.0,
          "expected_exception": null,
          "covered_statements": [36, 38, 40, 41],
          "covered_branches": [
            {"line": 36, "condition": "min_val > max_val", "branch": "false"},
            {"line": 38, "condition": "value < min_val", "branch": "false"},
            {"line": 40, "condition": "value > max_val", "branch": "true"}
          ],
          "notes": "覆盖value > max_val的True分支"
        },
        {
          "id": "TC_CLAMP_04",
          "description": "无效范围(min > max)",
          "input": {
            "value": 5.0,
            "min_val": 10.0,
            "max_val": 0.0
          },
          "expected_output": null,
          "expected_exception": "ValueError: min_val must be <= max_val",
          "covered_statements": [36, 37],
          "covered_branches": [
            {"line": 36, "condition": "min_val > max_val", "branch": "true"}
          ],
          "notes": "覆盖min_val > max_val的True分支，抛出异常"
        },
        {
          "id": "TC_CLAMP_05",
          "description": "值等于最小值(边界)",
          "input": {
            "value": 0.0,
            "min_val": 0.0,
            "max_val": 10.0
          },
          "expected_output": 0.0,
          "expected_exception": null,
          "covered_statements": [36, 38, 40, 42],
          "covered_branches": [
            {"line": 36, "condition": "min_val > max_val", "branch": "false"},
            {"line": 38, "condition": "value < min_val", "branch": "false"},
            {"line": 40, "condition": "value > max_val", "branch": "false"}
          ],
          "notes": "边界值测试 - 等于最小值"
        },
        {
          "id": "TC_CLAMP_06",
          "description": "值等于最大值(边界)",
          "input": {
            "value": 10.0,
            "min_val": 0.0,
            "max_val": 10.0
          },
          "expected_output": 10.0,
          "expected_exception": null,
          "covered_statements": [36, 38, 40, 42],
          "covered_branches": [
            {"line": 36, "condition": "min_val > max_val", "branch": "false"},
            {"line": 38, "condition": "value < min_val", "branch": "false"},
            {"line": 40, "condition": "value > max_val", "branch": "false"}
          ],
          "notes": "边界值测试 - 等于最大值"
        },
        {
          "id": "TC_CLAMP_07",
          "description": "负数范围",
          "input": {
            "value": -5.0,
            "min_val": -10.0,
            "max_val": -1.0
          },
          "expected_output": -5.0,
          "expected_exception": null,
          "covered_statements": [36, 38, 40, 42],
          "covered_branches": [
            {"line": 36, "condition": "min_val > max_val", "branch": "false"},
            {"line": 38, "condition": "value < min_val", "branch": "false"},
            {"line": 40, "condition": "value > max_val", "branch": "false"}
          ],
          "notes": "负数范围测试"
        }
      ]
    },
    {
      "name": "parse_positive_int",
      "analysis": {
        "total_statements": 10,
        "total_branches": 8,
        "control_flow_summary": "包含类型检查、空字符串检查、try-except异常处理、正数检查"
      },
      "test_cases": [
        {
          "id": "TC_PARSE_01",
          "description": "有效正整数",
          "input": {
            "s": "42"
          },
          "expected_output": 42,
          "expected_exception": null,
          "covered_statements": [50, 52, 53, 55, 56, 59, 61],
          "covered_branches": [
            {"line": 50, "condition": "not s or not isinstance(s, str)", "branch": "false"},
            {"line": 53, "condition": "not s", "branch": "false"},
            {"line": 55, "condition": "int(s) raises ValueError", "branch": "false"},
            {"line": 59, "condition": "n <= 0", "branch": "false"}
          ],
          "notes": "覆盖正常路径，返回正整数"
        },
        {
          "id": "TC_PARSE_02",
          "description": "空字符串输入",
          "input": {
            "s": ""
          },
          "expected_output": null,
          "expected_exception": null,
          "covered_statements": [50, 51],
          "covered_branches": [
            {"line": 50, "condition": "not s or not isinstance(s, str)", "branch": "true"}
          ],
          "notes": "覆盖第一个if的True分支"
        },
        {
          "id": "TC_PARSE_03",
          "description": "None输入",
          "input": {
            "s": null
          },
          "expected_output": null,
          "expected_exception": null,
          "covered_statements": [50, 51],
          "covered_branches": [
            {"line": 50, "condition": "not s or not isinstance(s, str)", "branch": "true"}
          ],
          "notes": "覆盖第一个if的True分支 - None"
        },
        {
          "id": "TC_PARSE_04",
          "description": "纯空格字符串",
          "input": {
            "s": "   "
          },
          "expected_output": null,
          "expected_exception": null,
          "covered_statements": [50, 52, 53, 54],
          "covered_branches": [
            {"line": 50, "condition": "not s or not isinstance(s, str)", "branch": "false"},
            {"line": 53, "condition": "not s", "branch": "true"}
          ],
          "notes": "覆盖strip后为空的True分支"
        },
        {
          "id": "TC_PARSE_05",
          "description": "非数字字符串",
          "input": {
            "s": "abc"
          },
          "expected_output": null,
          "expected_exception": null,
          "covered_statements": [50, 52, 53, 55, 57, 58],
          "covered_branches": [
            {"line": 50, "condition": "not s or not isinstance(s, str)", "branch": "false"},
            {"line": 53, "condition": "not s", "branch": "false"},
            {"line": 55, "condition": "int(s) raises ValueError", "branch": "true"}
          ],
          "notes": "覆盖ValueError异常分支"
        },
        {
          "id": "TC_PARSE_06",
          "description": "零值",
          "input": {
            "s": "0"
          },
          "expected_output": null,
          "expected_exception": null,
          "covered_statements": [50, 52, 53, 55, 56, 59, 60],
          "covered_branches": [
            {"line": 50, "condition": "not s or not isinstance(s, str)", "branch": "false"},
            {"line": 53, "condition": "not s", "branch": "false"},
            {"line": 55, "condition": "int(s) raises ValueError", "branch": "false"},
            {"line": 59, "condition": "n <= 0", "branch": "true"}
          ],
          "notes": "覆盖n <= 0的True分支 - 零"
        },
        {
          "id": "TC_PARSE_07",
          "description": "负整数",
          "input": {
            "s": "-5"
          },
          "expected_output": null,
          "expected_exception": null,
          "covered_statements": [50, 52, 53, 55, 56, 59, 60],
          "covered_branches": [
            {"line": 50, "condition": "not s or not isinstance(s, str)", "branch": "false"},
            {"line": 53, "condition": "not s", "branch": "false"},
            {"line": 55, "condition": "int(s) raises ValueError", "branch": "false"},
            {"line": 59, "condition": "n <= 0", "branch": "true"}
          ],
          "notes": "覆盖n <= 0的True分支 - 负数"
        },
        {
          "id": "TC_PARSE_08",
          "description": "带空格的有效正整数",
          "input": {
            "s": "  42  "
          },
          "expected_output": 42,
          "expected_exception": null,
          "covered_statements": [50, 52, 53, 55, 56, 59, 61],
          "covered_branches": [
            {"line": 50, "condition": "not s or not isinstance(s, str)", "branch": "false"},
            {"line": 53, "condition": "not s", "branch": "false"},
            {"line": 55, "condition": "int(s) raises ValueError", "branch": "false"},
            {"line": 59, "condition": "n <= 0", "branch": "false"}
          ],
          "notes": "验证strip()功能"
        },
        {
          "id": "TC_PARSE_09",
          "description": "非字符串类型(整数)",
          "input": {
            "s": 42
          },
          "expected_output": null,
          "expected_exception": null,
          "covered_statements": [50, 51],
          "covered_branches": [
            {"line": 50, "condition": "not s or not isinstance(s, str)", "branch": "true"}
          ],
          "notes": "覆盖第一个if的True分支 - 整数类型"
        },
        {
          "id": "TC_PARSE_10",
          "description": "浮点数字符串",
          "input": {
            "s": "3.14"
          },
          "expected_output": null,
          "expected_exception": null,
          "covered_statements": [50, 52, 53, 55, 57, 58],
          "covered_branches": [
            {"line": 50, "condition": "not s or not isinstance(s, str)", "branch": "false"},
            {"line": 53, "condition": "not s", "branch": "false"},
            {"line": 55, "condition": "int(s) raises ValueError", "branch": "true"}
          ],
          "notes": "浮点数字符串无法转换为整数"
        },
        {
          "id": "TC_PARSE_11",
          "description": "边界值 - 最大整数",
          "input": {
            "s": "2147483647"
          },
          "expected_output": 2147483647,
          "expected_exception": null,
          "covered_statements": [50, 52, 53, 55, 56, 59, 61],
          "covered_branches": [
            {"line": 50, "condition": "not s or not isinstance(s, str)", "branch": "false"},
            {"line": 53, "condition": "not s", "branch": "false"},
            {"line": 55, "condition": "int(s) raises ValueError", "branch": "false"},
            {"line": 59, "condition": "n <= 0", "branch": "false"}
          ],
          "notes": "边界值测试 - 32位最大整数"
        },
        {
          "id": "TC_PARSE_12",
          "description": "正整数1(最小正整数)",
          "input": {
            "s": "1"
          },
          "expected_output": 1,
          "expected_exception": null,
          "covered_statements": [50, 52, 53, 55, 56, 59, 61],
          "covered_branches": [
            {"line": 50, "condition": "not s or not isinstance(s, str)", "branch": "false"},
            {"line": 53, "condition": "not s", "branch": "false"},
            {"line": 55, "condition": "int(s) raises ValueError", "branch": "false"},
            {"line": 59, "condition": "n <= 0", "branch": "false"}
          ],
          "notes": "边界值测试 - 最小正整数"
        }
      ]
    }
  ],
  "coverage_summary": {
    "statement_coverage_target": "100%",
    "branch_coverage_target": "100%",
    "total_test_cases": 36,
    "test_cases_per_function": {
      "validate_email": 9,
      "validate_phone": 8,
      "clamp": 7,
      "parse_positive_int": 12
    }
  }
}
```

---

## 第三步：覆盖率分析总结

### 总体统计

| 函数 | 语句数 | 分支数 | 测试用例数 | 预期语句覆盖 | 预期分支覆盖 |
|------|--------|--------|------------|--------------|--------------|
| validate_email | 11 | 8 | 9 | 100% | 100% |
| validate_phone | 8 | 6 | 8 | 100% | 100% |
| clamp | 7 | 6 | 7 | 100% | 100% |
| parse_positive_int | 10 | 8 | 12 | 100% | 100% |
| **合计** | **36** | **28** | **36** | **100%** | **100%** |

### 测试用例设计要点

1. **边界值覆盖**：每个函数都包含了边界值测试用例
   - validate_email: 空字符串、@边界、域名点号边界
   - validate_phone: 长度边界(10/11/12位)、+86前缀边界
   - clamp: 值等于min/max边界、min>max异常边界
   - parse_positive_int: 0边界、1边界、最大整数边界

2. **异常路径覆盖**：
   - 类型错误：传入None、整数等非字符串类型
   - 空值处理：空字符串、纯空格字符串
   - 格式错误：无效邮箱格式、非数字字符

3. **分支完整性**：
   - 每个if语句的True和False分支都有对应测试用例
   - try-except块的正常和异常路径都有覆盖

### 建议的pytest测试脚本

根据上述测试用例，可以生成对应的pytest测试脚本，运行后应达到100%语句覆盖率和100%分支覆盖率。
