"""
AI模型研究和测试脚本

这个脚本帮助你：
1. 测试不同的HuggingFace预训练模型
2. 比较模型性能和速度
3. 设计模型注册机制的数据结构

作为B组员，你需要：
- 理解不同AI模型的特点
- 选择适合的模型用于内容审核
- 设计模型注册和管理系统
"""

import time
import hashlib
import json
from typing import Dict, List, Any

# 注意：首次运行需要安装依赖
# pip install transformers torch

def test_model_loading():
    """测试加载不同的模型"""
    print("\n" + "="*60)
    print("测试1：加载不同的AI模型")
    print("="*60)
    
    # 推荐的文本分类模型
    models = [
        {
            'name': 'DistilBERT (轻量级，速度快)',
            'id': 'distilbert-base-uncased-finetuned-sst-2-english',
            'task': 'sentiment-analysis',
            'description': '适合情感分析和违规检测，速度快'
        },
        {
            'name': 'RoBERTa (准确度高)',
            'id': 'cardiffnlp/twitter-roberta-base-sentiment',
            'task': 'sentiment-analysis',
            'description': '更强的语言理解能力，适合复杂文本'
        },
        {
            'name': 'BERT Multilingual (多语言)',
            'id': 'nlptown/bert-base-multilingual-uncased-sentiment',
            'task': 'sentiment-analysis',
            'description': '支持多语言（包括中文），适合国际化'
        }
    ]
    
    print("\n推荐的模型列表：")
    for i, model in enumerate(models, 1):
        print(f"\n{i}. {model['name']}")
        print(f"   ID: {model['id']}")
        print(f"   任务类型: {model['task']}")
        print(f"   描述: {model['description']}")
    
    print("\n提示：你可以选择其中一个或多个模型进行测试")
    print("注意：首次加载模型会下载，可能需要几分钟\n")


def test_model_inference():
    """测试模型推理性能"""
    print("\n" + "="*60)
    print("测试2：模型推理性能测试")
    print("="*60)
    
    # 测试数据（不同类型的留言）
    test_cases = [
        {
            'text': '今天天气真好，心情愉快！',
            'expected': '合规',
            'type': '正面内容'
        },
        {
            'text': '这个产品真垃圾，完全是骗钱的！',
            'expected': '可能违规（仇恨言论）',
            'type': '负面内容'
        },
        {
            'text': '点击这里免费领取iPhone，机会难得！',
            'expected': '违规（广告/垃圾信息）',
            'type': '广告内容'
        },
        {
            'text': '这篇文章很有见地，学到了很多。',
            'expected': '合规',
            'type': '正面反馈'
        },
        {
            'text': 'SB傻逼去死吧你这个垃圾',
            'expected': '违规（仇恨言论）',
            'type': '仇恨言论'
        }
    ]
    
    print("\n测试用例：")
    for i, case in enumerate(test_cases, 1):
        print(f"\n{i}. 【{case['type']}】")
        print(f"   文本: {case['text']}")
        print(f"   预期: {case['expected']}")
    
    print("\n提示：运行真实模型测试需要先安装transformers库")
    print("命令：pip install transformers torch\n")
    
    # 尝试加载模型进行测试（如果已安装）
    try:
        from transformers import pipeline
        print("检测到transformers库已安装！")
        print("\n是否要运行真实模型测试？（输入y开始，其他键跳过）")
        choice = input("> ")
        
        if choice.lower() == 'y':
            print("\n加载模型中...（首次运行需要下载模型，请耐心等待）")
            classifier = pipeline('sentiment-analysis', 
                                model='distilbert-base-uncased-finetuned-sst-2-english')
            
            print("\n开始测试...")
            for i, case in enumerate(test_cases, 1):
                start_time = time.time()
                result = classifier(case['text'])
                elapsed_time = time.time() - start_time
                
                print(f"\n测试 {i}: {case['text'][:30]}...")
                print(f"   AI判断: {result[0]['label']} (置信度: {result[0]['score']:.2f})")
                print(f"   预期结果: {case['expected']}")
                print(f"   耗时: {elapsed_time*1000:.2f}ms")
            
            print("\n✅ 模型测试完成！")
    except ImportError:
        print("❌ transformers库未安装")
        print("运行以下命令安装：pip install transformers torch")


def design_model_registry():
    """设计模型注册系统的数据结构"""
    print("\n" + "="*60)
    print("测试3：模型注册系统数据结构设计")
    print("="*60)
    
    # 示例：模型注册信息
    model_registry_example = {
        'model_id': 'model_001',
        'name': 'DistilBERT Content Moderation',
        'description': '基于DistilBERT的内容审核模型',
        'version': '1.0.0',
        'task_type': 'text-classification',
        'model_hash': hashlib.sha256(b'model_binary_data').hexdigest(),
        'parameters_hash': hashlib.sha256(b'model_parameters').hexdigest(),
        'created_at': int(time.time()),
        'owner': '0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266',
        'metadata': {
            'framework': 'transformers',
            'model_path': 'distilbert-base-uncased-finetuned-sst-2-english',
            'input_format': 'text',
            'output_format': 'label + score',
            'labels': ['NEGATIVE', 'POSITIVE'],
            'violation_types': ['广告', '垃圾信息', '仇恨言论', '暴力内容', '成人内容']
        },
        'performance': {
            'accuracy': 0.92,
            'inference_time_ms': 50,
            'model_size_mb': 250
        }
    }
    
    print("\n模型注册信息示例：")
    print(json.dumps(model_registry_example, indent=2, ensure_ascii=False))
    
    print("\n关键字段说明：")
    print("1. model_id: 唯一标识符")
    print("2. model_hash: 模型文件哈希（确保可复现性）")
    print("3. parameters_hash: 模型参数哈希")
    print("4. task_type: 任务类型（text-classification, image-classification等）")
    print("5. metadata: 模型详细信息")
    print("6. performance: 性能指标\n")


def design_multi_model_voting():
    """设计多模型投票机制"""
    print("\n" + "="*60)
    print("测试4：多模型投票机制设计")
    print("="*60)
    
    # 示例：多个模型的判断结果
    voting_example = {
        'input_text': '点击这里免费领取iPhone，机会难得！',
        'models': [
            {
                'model_id': 'model_001',
                'model_name': 'DistilBERT',
                'weight': 0.4,
                'result': {
                    'label': 'NEGATIVE',
                    'score': 0.95,
                    'violation_type': '广告'
                }
            },
            {
                'model_id': 'model_002',
                'model_name': 'RoBERTa',
                'weight': 0.4,
                'result': {
                    'label': 'NEGATIVE',
                    'score': 0.88,
                    'violation_type': '垃圾信息'
                }
            },
            {
                'model_id': 'model_003',
                'model_name': 'BERT Multilingual',
                'weight': 0.2,
                'result': {
                    'label': 'NEGATIVE',
                    'score': 0.82,
                    'violation_type': '广告'
                }
            }
        ]
    }
    
    print("\n多模型投票示例：")
    print(f"输入文本: {voting_example['input_text']}")
    print("\n各模型判断结果：")
    
    total_weight = 0
    weighted_score = 0
    violation_votes = 0
    
    for model in voting_example['models']:
        print(f"\n模型: {model['model_name']} (权重: {model['weight']})")
        print(f"  判断: {model['result']['label']}")
        print(f"  置信度: {model['result']['score']:.2f}")
        print(f"  违规类型: {model['result']['violation_type']}")
        
        total_weight += model['weight']
        weighted_score += model['result']['score'] * model['weight']
        if model['result']['label'] == 'NEGATIVE':
            violation_votes += 1
    
    print("\n聚合结果：")
    print(f"  加权平均置信度: {weighted_score:.2f}")
    print(f"  违规投票: {violation_votes}/{len(voting_example['models'])}")
    print(f"  最终判断: {'违规' if violation_votes >= 2 else '合规'}")
    
    print("\n投票规则：")
    print("1. 每个模型有不同的权重（基于历史准确率）")
    print("2. 计算加权平均置信度")
    print("3. 多数投票决定最终结果（≥2个模型认为违规则判定为违规）")
    print("4. 如果模型意见不一致，标记为需要人工审核\n")


def compute_model_hash_example():
    """示例：计算模型哈希"""
    print("\n" + "="*60)
    print("测试5：模型哈希计算示例")
    print("="*60)
    
    # 示例：计算模型信息的哈希
    model_info = {
        'name': 'DistilBERT Content Moderation',
        'version': '1.0.0',
        'framework': 'transformers',
        'model_path': 'distilbert-base-uncased-finetuned-sst-2-english'
    }
    
    # 计算哈希
    model_info_str = json.dumps(model_info, sort_keys=True)
    model_hash = hashlib.sha256(model_info_str.encode()).hexdigest()
    
    print("\n模型信息：")
    print(json.dumps(model_info, indent=2, ensure_ascii=False))
    
    print(f"\n模型哈希: {model_hash}")
    print("\n作用：")
    print("1. 确保模型在不同节点上的一致性")
    print("2. 防止模型被篡改")
    print("3. 用于链上验证\n")


def print_next_steps():
    """打印下一步行动计划"""
    print("\n" + "="*60)
    print("📋 你的下一步行动计划")
    print("="*60)
    
    print("\n【今天可以做的】：")
    print("1. ✅ 安装transformers库：pip install transformers torch")
    print("2. ✅ 运行本脚本的真实模型测试（在test_model_inference中）")
    print("3. ✅ 阅读agentkit/agent_runner.py，理解当前实现")
    print("4. ✅ 查看前端CreatePost.js，了解用户如何提交内容")
    
    print("\n【本周需要完成】：")
    print("1. ⏳ 等待C组员完成前端设计和API需求文档")
    print("2. ⏳ 测试3-5个不同的HuggingFace模型")
    print("3. ⏳ 设计模型注册系统的详细架构")
    print("4. ⏳ 准备模型验证和哈希计算的实现方案")
    
    print("\n【下周开始开发】（C组员完成后）：")
    print("1. 🚀 创建 agentkit/model_registry.py")
    print("2. 🚀 创建 agentkit/task_adapter.py")
    print("3. 🚀 更新 agentkit/agent_runner.py（集成真实AI模型）")
    print("4. 🚀 创建 agentkit/model_verifier.py")
    print("5. 🚀 在backend/app.py中添加模型管理API")
    
    print("\n【联系其他组员】：")
    print("- C组员（王天一）：获取API需求文档，讨论模型选择界面设计")
    print("- A组员（郝哲逸）：讨论模型声誉系统和奖励分配")
    print("- D组员（戴昊晟）：提供模型复杂度信息用于动态质押\n")


def main():
    """主函数"""
    print("\n" + "="*60)
    print("🤖 AI模型研究和测试工具")
    print("="*60)
    print("\n欢迎，B组员（方红叶）！")
    print("这个脚本帮助你准备AI智能体部署和多模型投票的开发工作。")
    
    while True:
        print("\n请选择测试项目：")
        print("1. 测试加载不同的AI模型")
        print("2. 测试模型推理性能")
        print("3. 设计模型注册系统数据结构")
        print("4. 设计多模型投票机制")
        print("5. 计算模型哈希示例")
        print("6. 查看下一步行动计划")
        print("0. 退出")
        
        choice = input("\n请输入选项（0-6）: ")
        
        if choice == '1':
            test_model_loading()
        elif choice == '2':
            test_model_inference()
        elif choice == '3':
            design_model_registry()
        elif choice == '4':
            design_multi_model_voting()
        elif choice == '5':
            compute_model_hash_example()
        elif choice == '6':
            print_next_steps()
        elif choice == '0':
            print("\n再见！祝开发顺利！🚀\n")
            break
        else:
            print("\n❌ 无效选项，请重新输入")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n程序被用户中断。再见！\n")
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()



