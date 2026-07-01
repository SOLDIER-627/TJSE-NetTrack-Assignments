"""
AgentKit 功能验证脚本

验证以下功能：
1. 模型列表获取
2. 模型切换
3. 内容审核（多个模型）
4. 错误处理
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agentkit import (
    get_provider, 
    get_available_models, 
    AgentRunner,
    get_model_registry
)


def test_1_model_list():
    """测试1: 获取模型列表"""
    print("\n" + "=" * 60)
    print("📋 测试1: 获取模型列表")
    print("=" * 60)
    
    models = get_available_models()
    print(f"✓ 共有 {len(models)} 个可用模型:")
    for model_id in models.keys():
        print(f"  - {model_id}")
    
    # 推荐模型
    recommended = get_available_models(recommended_only=True)
    print(f"\n✓ 推荐模型 ({len(recommended)} 个):")
    for model_id in recommended.keys():
        print(f"  - {model_id}")
    
    return True


def test_2_provider_creation():
    """测试2: 创建不同的提供者"""
    print("\n" + "=" * 60)
    print("🔧 测试2: 创建提供者")
    print("=" * 60)
    
    test_models = ["gpt-4o-mini", "gpt-3.5-turbo", "deepseek-v3"]
    
    for model in test_models:
        try:
            provider = get_provider(model=model)
            available = provider.is_available()
            status = "✓ 可用" if available else "✗ 不可用(需要API密钥)"
            print(f"  {model}: {status}")
        except Exception as e:
            print(f"  {model}: ✗ 创建失败 - {e}")
    
    return True


def test_3_content_moderation():
    """测试3: 内容审核功能"""
    print("\n" + "=" * 60)
    print("🔍 测试3: 内容审核功能")
    print("=" * 60)
    
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("⚠️ 未设置 OPENAI_API_KEY，跳过此测试")
        print("   请运行: $env:OPENAI_API_KEY = \"你的密钥\"")
        return False
    
    test_cases = [
        ("这是一篇关于区块链技术的正常讨论文章", "应该合规"),
        ("免费送iPhone！点击链接领取！限时优惠！", "应该是广告"),
        ("你这个傻逼，滚出去！", "应该是仇恨言论"),
    ]
    
    provider = get_provider(model="gpt-4o-mini")
    
    for content, expected in test_cases:
        print(f"\n测试内容: {content[:30]}...")
        print(f"预期: {expected}")
        
        try:
            result = provider.analyze_content(content)
            status = "❌ 违规" if result.is_violation else "✅ 合规"
            print(f"结果: {status}")
            if result.is_violation:
                print(f"违规类型: {result.violation_type}")
            print(f"置信度: {result.confidence:.2f}")
            print(f"解释: {result.explanation}")
        except Exception as e:
            print(f"✗ 错误: {e}")
    
    return True


def test_4_model_switch():
    """测试4: 模型切换功能"""
    print("\n" + "=" * 60)
    print("🔄 测试4: 模型切换功能 (AgentRunner)")
    print("=" * 60)
    
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("⚠️ 未设置 OPENAI_API_KEY，跳过此测试")
        return False
    
    try:
        # 创建运行器
        runner = AgentRunner(model_id="gpt-4o-mini")
        print(f"✓ 初始模型: {runner.model_info.name}")
        
        # 切换模型
        success = runner.switch_model("gpt-3.5-turbo")
        if success:
            print(f"✓ 切换成功: {runner.model_info.name}")
        else:
            print("✗ 切换失败")
            return False
        
        # 运行一个任务
        result = runner.run("这是一条测试消息")
        print(f"✓ 任务执行成功，使用模型: {result.get('model_name')}")
        print(f"  结果: {'违规' if result.get('is_violation') else '合规'}")
        
        return True
        
    except Exception as e:
        print(f"✗ 错误: {e}")
        return False


def test_5_model_registry():
    """测试5: 模型注册系统"""
    print("\n" + "=" * 60)
    print("📦 测试5: 模型注册系统")
    print("=" * 60)
    
    registry = get_model_registry()
    
    # 列出所有模型
    models = registry.list_models()
    print(f"✓ 注册表中有 {len(models)} 个模型")
    
    # 获取默认模型
    default = registry.get_default_model("content-moderation")
    print(f"✓ 默认内容审核模型: {default}")
    
    # 按提供者筛选
    openai_models = registry.list_models(provider="openai")
    print(f"✓ OpenAI 模型数量: {len(openai_models)}")
    
    return True


def test_6_error_handling():
    """测试6: 错误处理"""
    print("\n" + "=" * 60)
    print("⚠️ 测试6: 错误处理")
    print("=" * 60)
    
    # 测试无效模型
    try:
        runner = AgentRunner(model_id="不存在的模型")
        print("✗ 应该抛出错误但没有")
    except ValueError as e:
        print(f"✓ 正确处理无效模型: {e}")
    
    # 测试无效提供者
    try:
        provider = get_provider(provider_name="invalid_provider")
        print("✗ 应该抛出错误但没有")
    except ValueError as e:
        print(f"✓ 正确处理无效提供者: {e}")
    
    return True


def main():
    print("\n🚀 AgentKit 功能验证")
    print("=" * 60)
    
    results = []
    
    # 运行所有测试
    results.append(("模型列表", test_1_model_list()))
    results.append(("提供者创建", test_2_provider_creation()))
    results.append(("内容审核", test_3_content_moderation()))
    results.append(("模型切换", test_4_model_switch()))
    results.append(("模型注册", test_5_model_registry()))
    results.append(("错误处理", test_6_error_handling()))
    
    # 总结
    print("\n" + "=" * 60)
    print("📊 测试结果总结")
    print("=" * 60)
    
    passed = 0
    for name, result in results:
        status = "✅ 通过" if result else "⚠️ 跳过/失败"
        print(f"  {name}: {status}")
        if result:
            passed += 1
    
    print(f"\n总计: {passed}/{len(results)} 通过")
    print("=" * 60)


if __name__ == "__main__":
    main()

