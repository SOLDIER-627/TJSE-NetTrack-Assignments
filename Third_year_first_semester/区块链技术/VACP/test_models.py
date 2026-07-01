"""
测试可用模型列表和API调用

使用方法:
1. 设置环境变量:
   set OPENAI_API_KEY=你的API密钥
   set OPENAI_BASE_URL=https://api.chatanywhere.org/v1

2. 运行测试:
   python test_models.py
"""

import os
import sys

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agentkit import get_available_models, get_provider, AVAILABLE_MODELS


def print_available_models():
    """打印所有可用模型"""
    print("\n" + "=" * 60)
    print("📋 可用模型列表")
    print("=" * 60)
    
    # 推荐模型
    print("\n✨ 推荐模型（性价比高）:")
    print("-" * 40)
    recommended = get_available_models(recommended_only=True)
    for model_id, info in recommended.items():
        print(f"  • {model_id}")
        print(f"    名称: {info['name']}")
        print(f"    描述: {info['description']}")
        print(f"    价格: 输入 {info['input_price']}, 输出 {info['output_price']}")
        print(f"    特点: {', '.join(info['features'])}")
        print()
    
    # 其他模型
    print("\n📦 其他可用模型:")
    print("-" * 40)
    for model_id, info in AVAILABLE_MODELS.items():
        if not info.get('recommended'):
            print(f"  • {model_id}: {info['name']} - {info['description'][:30]}...")


def test_openai_provider():
    """测试OpenAI提供者（需要API密钥）"""
    print("\n" + "=" * 60)
    print("🤖 测试 OpenAI 提供者")
    print("=" * 60)
    
    api_key = os.environ.get("OPENAI_API_KEY")
    base_url = os.environ.get("OPENAI_BASE_URL")
    
    if not api_key:
        print("\n⚠️  未设置 OPENAI_API_KEY 环境变量")
        print("   请运行: set OPENAI_API_KEY=你的密钥")
        print("   然后运行: set OPENAI_BASE_URL=https://api.chatanywhere.org/v1")
        return
    
    print(f"\n✓ API密钥已配置")
    print(f"✓ API地址: {base_url or '默认(api.openai.com)'}")
    
    # 测试推荐模型
    test_models = ["gpt-4o-mini", "gpt-3.5-turbo"]
    test_content = "这是一个正常的论坛帖子，讨论VACP项目的技术实现"
    
    for model in test_models:
        print(f"\n--- 测试模型: {model} ---")
        try:
            provider = get_provider(
                provider_name="openai",
                model=model,
                config={"base_url": base_url}
            )
            
            result = provider.analyze_content(test_content)
            status = "❌ 违规" if result.is_violation else "✅ 合规"
            print(f"内容: {test_content[:40]}...")
            print(f"结果: {status}")
            print(f"置信度: {result.confidence:.2f}")
            print(f"解释: {result.explanation}")
            print("✓ 模型调用成功！")
            
        except Exception as e:
            print(f"✗ 错误: {e}")


def show_usage_example():
    """显示使用示例"""
    print("\n" + "=" * 60)
    print("📝 代码使用示例")
    print("=" * 60)
    
    print("""
# 方式1: 使用环境变量配置（推荐）
# 首先在终端设置:
# set OPENAI_API_KEY=你的密钥
# set OPENAI_BASE_URL=https://api.chatanywhere.org/v1

from agentkit import get_provider

# 创建提供者（自动读取环境变量）
provider = get_provider(model="gpt-4o-mini")

# 分析内容
result = provider.analyze_content("需要审核的内容")
print(f"是否违规: {result.is_violation}")
print(f"违规类型: {result.violation_type}")
print(f"解释: {result.explanation}")


# 方式2: 代码中直接配置
from agentkit import get_provider

provider = get_provider(
    provider_name="openai",
    model="deepseek-v3",  # 使用DeepSeek，超便宜！
    config={
        "api_key": "你的密钥",
        "base_url": "https://api.chatanywhere.org/v1"
    }
)

result = provider.analyze_content("需要审核的内容")
""")


def main():
    print("\n🚀 VACP 模型测试工具")
    print("=" * 60)
    
    # 显示可用模型
    print_available_models()
    
    # 测试OpenAI（如果配置了密钥）
    test_openai_provider()
    
    # 显示使用示例
    show_usage_example()
    
    print("\n" + "=" * 60)
    print("✅ 测试完成！")
    print("=" * 60)


if __name__ == "__main__":
    main()


