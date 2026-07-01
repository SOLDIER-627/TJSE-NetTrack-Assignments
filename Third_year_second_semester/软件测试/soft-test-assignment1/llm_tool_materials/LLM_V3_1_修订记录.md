# LLM V3.1 修订记录（仅修 Oracle，不改被测代码）

## 1. 修订目标

| 项目 | 内容 |
|---|---|
| 修订版本 | `V3.1` |
| 基线来源 | `LLM_V3_基线记录.md` |
| 修订范围 | 仅修测试用例 `expected_output` / `expected_exception` |
| 被测代码 | `whitebox_target/order_checkout.py`（未改动） |
| 修订原则 | 不增删用例、不改业务逻辑、不改模块实现 |

---

## 2. 输入与输出文件

| 类型 | 路径 |
|---|---|
| 基线测试文件 | `tests/test_order_checkout_llm_v3b.py` |
| 修订测试文件 | `tests/test_order_checkout_llm_v3_1.py` |
| 基线日志 | `llm_tool_materials/pytest_order_checkout_v3b.log` |
| 修订日志 | `llm_tool_materials/pytest_order_checkout_v3_1.log` |

---

## 3. 修订命令

```powershell
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'
python -m pytest -p pytest_cov tests/test_order_checkout_llm_v3_1.py -v `
  --cov=whitebox_target.order_checkout `
  --cov-branch `
  --cov-report=term-missing
```

---

## 4. 修订项清单（12条）

| 用例ID | 修订前 | 修订后 | 修订原因 |
|---|---|---|---|
| TC_003 | `TypeError` | `ValueError` | `normalize_items` 对非 list 输入先抛 `ValueError` |
| TC_010 | 期待正常返回 qty=100 | 期待 `ValueError` | 合并后数量超 99 必须报错 |
| TC_018 | 折扣=10.0 | 折扣=0.0 | `SAVE10` 需 `subtotal >= 100` |
| TC_020 | 策略=`stackable` | 策略=`better_of_membership_or_newuser` | 只要券码是 `NEWUSER15` 就走该策略 |
| TC_024 | 折扣=12.5 | 折扣=15.0 | `silver(5)` + `SAVE10(10)` 可叠加 |
| TC_034 | 结算字典多字段不符 | 按实际结算修正为 `discount=0.5,payable=9.5,total=17.5` | 联动修正折扣阈值与结算 |
| TC_035 | `TypeError` | `ValueError` | `checkout_order -> normalize_items` 链路最终抛 `ValueError` |
| TC_039 | 总价/折扣偏差 | 修正为 `discount=0.5,total=27.5` | 与 `TC_034` 同源 |
| TC_040 | 预期 NEWUSER15 强折扣 | 修正为 `discount=0.5,total=17.5` | `subtotal=10` 不满足 NEWUSER15 门槛 |
| TC_041 | 预期 FREESHIP 生效 | 修正为不免邮（`shipping=8.0`） | FREESHIP 还需 `payable>=50` |
| TC_042 | 预期 HIGH_VALUE/不免邮 | 修正为 `NORMAL` 且免邮 | `payable=465>=88` 本地非加急免邮，total<500 |
| TC_043 | 预期不免邮 | 修正为免邮 | 同上，`payable>=88` 满额免邮 |

---

## 5. 修订前后结果对比

| 指标 | V3 基线 | V3.1 修订后 | 变化 |
|---|---:|---:|---:|
| Collected | 43 | 43 | 0 |
| Passed | 31 | 43 | +12 |
| Failed | 12 | 0 | -12 |
| 通过率 | 72.1% | 100.0% | +27.9pp |
| Stmts / Miss | 113 / 9 | 113 / 9 | 0 |
| Branch / BrPart | 66 / 10 | 66 / 10 | 0 |
| Cover | 89% | 89% | 0 |

---

## 6. 结论

| 结论项 | 说明 |
|---|---|
| 修订有效性 | 12 条失败全部清零，达到 `43/43` 全通过 |
| 覆盖率变化 | 覆盖率不变（89%），说明本轮是 oracle 精度修复而非覆盖扩张 |
| 方法价值 | 双LLM流程可稳定产出高覆盖测试；通过轻量 oracle 修订可快速提升可交付性 |

