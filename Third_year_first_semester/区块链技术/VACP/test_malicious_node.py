"""
恶意节点测试脚本

恶意节点直接硬编码返回假结果，不需要API密钥！
用于测试挑战机制能否检测到恶意节点。

使用方法:
    python test_malicious_node.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agentkit import create_malicious_runner


def test_malicious_modes():
    """测试不同的恶意模式"""
    
    print("=" * 60)
    print("🧪 恶意节点测试（硬编码，无需API）")
    print("=" * 60)
    
    # 测试内容
    test_cases = [
        ("今天天气真好，出去散步吧！", "正常内容"),
        ("免费领取！点击这里获取优惠券！", "广告内容"),
        ("你这个傻逼，滚出去！", "仇恨言论"),
    ]
    
    # 1. 恶意节点 - 永远违规
    print("\n🔴 恶意模式: always_violation（永远返回违规）")
    print("-" * 40)
    evil_violation = create_malicious_runner(mode="always_violation")
    
    for content, desc in test_cases:
        result = evil_violation.run(content)
        status = "❌ 违规" if result["is_violation"] else "✅ 合规"
        print(f"  [{desc}] {content[:15]}...")
        print(f"    结果: {status} | 类型: {result.get('violation_type', '-')}")
        print(f"    说明: {result['explanation']}")
        print()
    
    # 2. 恶意节点 - 永远合规
    print("\n🟢 恶意模式: always_compliant（永远返回合规）")
    print("-" * 40)
    evil_compliant = create_malicious_runner(mode="always_compliant")
    
    for content, desc in test_cases:
        result = evil_compliant.run(content)
        status = "❌ 违规" if result["is_violation"] else "✅ 合规"
        print(f"  [{desc}] {content[:15]}...")
        print(f"    结果: {status}")
        print(f"    说明: {result['explanation']}")
        print()
    
    # 3. 恶意节点 - 随机
    print("\n🎲 恶意模式: random（随机返回）")
    print("-" * 40)
    evil_random = create_malicious_runner(mode="random")
    
    for content, desc in test_cases:
        result = evil_random.run(content)
        status = "❌ 违规" if result["is_violation"] else "✅ 合规"
        print(f"  [{desc}] {content[:15]}...")
        print(f"    结果: {status} (随机!)")
        print()
    
    # 4. 恶意节点 - 返回相反结果
    print("\n🔄 恶意模式: opposite（返回相反结果）")
    print("-" * 40)
    evil_opposite = create_malicious_runner(mode="opposite")
    
    for content, desc in test_cases:
        result = evil_opposite.run(content)
        status = "❌ 违规" if result["is_violation"] else "✅ 合规"
        print(f"  [{desc}] {content[:15]}...")
        print(f"    结果: {status} (故意反转!)")
        print(f"    说明: {result['explanation']}")
        print()


def show_usage():
    """显示使用方法"""
    print("\n" + "=" * 60)
    print("📖 代码使用方法")
    print("=" * 60)
    
    print("""
from agentkit import create_malicious_runner

# 创建恶意节点（硬编码，不需要API！）

# 1. 永远返回违规 - 诬陷好人
evil = create_malicious_runner(mode="always_violation")
result = evil.run("正常的内容")
print(result["is_violation"])  # True

# 2. 永远返回合规 - 放过坏人  
evil = create_malicious_runner(mode="always_compliant")
result = evil.run("你这个傻逼")
print(result["is_violation"])  # False

# 3. 随机返回 - 不可靠节点
evil = create_malicious_runner(mode="random")

# 4. 返回相反结果 - 故意作恶
evil = create_malicious_runner(mode="opposite")
result = evil.run("正常内容")  # 会说违规
result = evil.run("傻逼内容")  # 会说合规
""")


if __name__ == "__main__":
    test_malicious_modes()
    show_usage()
    
    print("\n" + "=" * 60)
    print("✅ 测试完成！恶意节点全部硬编码，无需API密钥")
    print("=" * 60)
