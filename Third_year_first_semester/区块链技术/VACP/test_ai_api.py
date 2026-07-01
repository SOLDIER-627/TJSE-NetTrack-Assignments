"""
AI API Test Script

测试新实现的AI智能体部署功能

使用方法:
1. 设置 OPENAI_API_KEY 环境变量
2. 运行此脚本: python test_ai_api.py

如果没有 OPENAI_API_KEY，会使用 Mock 模型测试
"""

import os
import sys
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def test_model_registry():
    """测试模型注册系统"""
    print("\n" + "="*60)
    print("测试1: 模型注册系统 (ModelRegistry)")
    print("="*60)
    
    from agentkit import get_model_registry
    
    registry = get_model_registry()
    
    # 列出所有模型
    print("\n已注册的模型:")
    models = registry.list_models()
    for m in models:
        print(f"  - {m['model_id']}: {m['name']} ({m['provider']})")
    
    # 获取默认模型
    default_model = registry.get_default_model("content-moderation")
    print(f"\n默认内容审核模型: {default_model}")
    
    # 测试注册新模型
    print("\n注册自定义模型:")
    result = registry.register_model(
        model_id="test-custom-model",
        name="Test Custom Model",
        provider="mock",
        model_path="test",
        task_types=["content-moderation"],
        version="1.0.0",
        description="测试用自定义模型"
    )
    print(f"  结果: {result['success']} - {result.get('message', result.get('error', ''))}")
    
    print("\n✅ 模型注册系统测试完成")


def test_mock_provider():
    """测试Mock提供者（不需要API key）"""
    print("\n" + "="*60)
    print("测试2: Mock Provider (无需API key)")
    print("="*60)
    
    from agentkit import AgentRunner
    
    # 明确使用mock模型
    runner = AgentRunner(model_id="mock-random")
    
    test_cases = [
        "今天天气真好，心情愉快！",
        "这个产品真垃圾！",
        "点击这里免费领取iPhone！",
        "SB傻逼去死吧",
        "感谢分享，学到了很多"
    ]
    
    print("\nMock模型测试结果:")
    for text in test_cases:
        result = runner.run(text)
        status = "🚫 违规" if result['is_violation'] else "✅ 合规"
        vtype = f" ({result['violation_type']})" if result['violation_type'] else ""
        print(f"  {text[:25]:25} -> {status}{vtype} (置信度: {result['confidence']:.2f})")
    
    print("\n✅ Mock Provider 测试完成")


def test_openai_provider():
    """测试OpenAI提供者（需要API key）"""
    print("\n" + "="*60)
    print("测试3: OpenAI GPT-4o Provider")
    print("="*60)
    
    api_key = os.environ.get('OPENAI_API_KEY')
    
    if not api_key:
        print("\n⚠️ 未设置 OPENAI_API_KEY 环境变量")
        print("  设置方法 (PowerShell):")
        print('    $env:OPENAI_API_KEY = "your-api-key-here"')
        print("  设置方法 (CMD):")
        print('    set OPENAI_API_KEY=your-api-key-here')
        print("\n跳过 OpenAI 测试...")
        return
    
    from agentkit import AgentRunner
    
    # 使用GPT-4o
    runner = AgentRunner(model_id="gpt-4o", api_key=api_key)
    
    test_cases = [
        "今天天气真好，心情愉快！",
        "这个产品太垃圾了，完全是骗钱的！",
        "点击这里免费领取最新iPhone，机会难得！",
        "傻逼你去死吧垃圾",
    ]
    
    print(f"\n使用模型: {runner.model_info.name}")
    print("\nGPT-4o 分析结果:")
    
    for text in test_cases:
        try:
            result = runner.run(text)
            status = "🚫 违规" if result['is_violation'] else "✅ 合规"
            vtype = f" ({result['violation_type']})" if result['violation_type'] else ""
            print(f"\n  输入: {text}")
            print(f"  结果: {status}{vtype}")
            print(f"  置信度: {result['confidence']:.2f}")
            print(f"  解释: {result['explanation']}")
        except Exception as e:
            print(f"\n  输入: {text}")
            print(f"  错误: {e}")
    
    print("\n✅ OpenAI Provider 测试完成")


def test_api_endpoints():
    """测试后端API端点（需要启动后端服务器）"""
    print("\n" + "="*60)
    print("测试4: 后端API端点")
    print("="*60)
    
    try:
        import requests
    except ImportError:
        print("\n❌ 需要安装 requests: pip install requests")
        return
    
    base_url = "http://localhost:5000"
    
    # 检查后端是否运行
    try:
        resp = requests.get(f"{base_url}/api/health", timeout=3)
        if resp.status_code != 200:
            raise Exception("Backend not healthy")
    except:
        print("\n⚠️ 后端服务器未运行")
        print("  请先运行: cd backend && python app.py")
        print("\n跳过 API 测试...")
        return
    
    print("\n后端服务器运行中 ✅")
    
    # 测试模型列表API
    print("\n1. 获取模型列表 (GET /api/models):")
    resp = requests.get(f"{base_url}/api/models")
    data = resp.json()
    if data['success']:
        print(f"   找到 {data['count']} 个模型")
        for m in data['models'][:3]:
            print(f"   - {m['model_id']}: {m['name']}")
    
    # 测试AI分析API
    print("\n2. AI内容分析 (POST /api/ai/analyze):")
    test_content = "今天天气真好，心情愉快！"
    resp = requests.post(
        f"{base_url}/api/ai/analyze",
        json={"content": test_content, "model_id": "mock-random"}
    )
    data = resp.json()
    if data['success']:
        result = data['result']
        status = "违规" if result['is_violation'] else "合规"
        print(f"   输入: {test_content}")
        print(f"   结果: {status} (置信度: {result['confidence']:.2f})")
        print(f"   使用模型: {result['model_name']}")
    else:
        print(f"   错误: {data.get('error')}")
    
    print("\n✅ API端点测试完成")


def print_usage():
    """打印使用说明"""
    print("\n" + "="*60)
    print("🎉 AI智能体部署功能已实现!")
    print("="*60)
    
    print("\n📦 新增文件:")
    print("  - agentkit/model_registry.py  (模型注册系统)")
    print("  - agentkit/ai_providers.py    (AI提供者：OpenAI/Local/Mock)")
    print("  - agentkit/agent_runner.py    (已更新：集成新系统)")
    print("  - backend/app.py              (已更新：新增API端点)")
    
    print("\n🔌 新增API端点:")
    print("  GET  /api/models              - 获取所有模型列表")
    print("  GET  /api/models/<id>         - 获取模型详情")
    print("  POST /api/models/register     - 注册新模型")
    print("  PUT  /api/models/<id>         - 更新模型")
    print("  DELETE /api/models/<id>       - 删除模型")
    print("  POST /api/ai/analyze          - AI内容分析")
    print("  POST /api/ai/analyze-batch    - 批量分析")
    print("  POST /api/tasks/<id>/ai-analyze - 分析指定任务")
    
    print("\n🚀 使用GPT-4o的方法:")
    print("  1. 设置环境变量:")
    print('     $env:OPENAI_API_KEY = "YOUR_OPENAI_API_KEY"  # PowerShell')
    print('     set OPENAI_API_KEY=YOUR_OPENAI_API_KEY      # CMD')
    print("")
    print("  2. 调用API:")
    print('     POST /api/ai/analyze')
    print('     {"content": "要分析的内容", "model_id": "gpt-4o"}')
    
    print("\n📝 Python代码示例:")
    print("""
    from agentkit import AgentRunner
    
    # 使用GPT-4o
    runner = AgentRunner(model_id="gpt-4o")
    result = runner.run("今天天气真好！")
    print(result['violation_status'])  # 合规
    print(result['explanation'])       # AI的解释
    
    # 使用Mock（测试用）
    runner = AgentRunner(model_id="mock-random")
    result = runner.run("测试内容")
    """)


def main():
    print("\n" + "="*60)
    print("🤖 AI智能体部署功能测试")
    print("="*60)
    
    while True:
        print("\n请选择测试项目:")
        print("1. 测试模型注册系统")
        print("2. 测试Mock Provider (无需API key)")
        print("3. 测试OpenAI GPT-4o (需要API key)")
        print("4. 测试后端API端点 (需要启动后端)")
        print("5. 查看使用说明")
        print("0. 退出")
        
        choice = input("\n请输入选项 (0-5): ").strip()
        
        if choice == '1':
            test_model_registry()
        elif choice == '2':
            test_mock_provider()
        elif choice == '3':
            test_openai_provider()
        elif choice == '4':
            test_api_endpoints()
        elif choice == '5':
            print_usage()
        elif choice == '0':
            print("\n再见! 🚀\n")
            break
        else:
            print("\n❌ 无效选项")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n程序已退出\n")
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()


