#!/usr/bin/env python3
"""
VACP Demo Script: Dramatic demonstration of content moderation AI
"""

import time
import json
import sys
from pathlib import Path

# Add parent directory to path to import agentkit
sys.path.insert(0, str(Path(__file__).parent.parent))

from web3 import Web3
from eth_account import Account
from agentkit import VACPClient, AgentRunner, ChallengeHandler


def print_header(text):
    """Print formatted header"""
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70 + "\n")


def print_step(step_num, description):
    """Print step description"""
    print(f"\n[场景 {step_num}] {description}")
    print("-" * 70)


def create_accounts():
    """Create demo accounts using Anvil test accounts"""
    # Use Anvil's pre-funded accounts for demo
    accounts = {
        "honest_node": {
            "address": "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266",
            "private_key": "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80"
        },
        "malicious_node": {
            "address": "0x70997970C51812dc3A010C7d01b50e0d17dc79C8",
            "private_key": "0x59c6995e998f97a5a0044966f0945389dc9e86dae88c7a8412f4603b6b78690d"
        },
        "juror1": {
            "address": "0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC",
            "private_key": "0x5de4111afa1a4b94908f83103eb1f1706367c2e68ca870fc3fb9a804cdab365a"
        },
        "juror2": {
            "address": "0x90F79bf6EB2c4f870365E785982E1f101E93b906",
            "private_key": "0x7c852118294e51e653712a81e05800f419141751be58f605c371e15141b007a6"
        },
        "juror3": {
            "address": "0x15d34AAf54267DB7D7c367839AAf71A00a2C6A65",
            "private_key": "0x47e179ec197488593b187f80a00eb0da91f1b9d0b13f873f9c309c1a7b6c4e5"
        }
    }
    return accounts


def setup_demo(rpc_url, registry_address, judge_address, accounts):
    """Setup demo environment"""
    print_header("VACP 演示：链上AI智能体协作框架")
    print("场景设定：去中心化社交平台的内容审核AI")
    print("")
    
    honest_client = VACPClient(
        rpc_url, registry_address, judge_address,
        accounts["honest_node"]["private_key"]
    )
    
    malicious_client = VACPClient(
        rpc_url, registry_address, judge_address,
        accounts["malicious_node"]["private_key"]
    )
    
    honest_runner = AgentRunner()
    malicious_runner = AgentRunner()
    
    challenge_handler = ChallengeHandler(honest_client, honest_runner)
    
    return {
        "honest_client": honest_client,
        "malicious_client": malicious_client,
        "honest_runner": honest_runner,
        "malicious_runner": malicious_runner,
        "challenge_handler": challenge_handler,
        "accounts": accounts
    }


def scene1_normal_submission(demo):
    """Scene 1: Normal result submission"""
    print_step(1, "第一幕：正常提交 - 中性推文审核")
    
    input_text = "今天天气真好"
    print(f"📝 输入文本: '{input_text}'")
    
    print("\n🤖 诚实节点处理中...")
    honest_result = demo["honest_runner"].run(input_text)
    print(f"✓ AI判断结果: {honest_result['label']} (置信度: {honest_result['score']:.2f})")
    
    print("\n🤖 恶意节点处理中（模拟）...")
    malicious_result = {"label": "NEGATIVE", "score": 0.95, "input": input_text}
    malicious_result_hash = demo["malicious_runner"].compute_result_hash(malicious_result)
    print(f"⚠️  恶意节点误判为: {malicious_result['label']}")
    
    print("\n📋 注册任务到链上...")
    task_hash = demo["honest_runner"].compute_task_hash({
        "task_type": "text-classification",
        "input": input_text
    })
    
    # 统一使用1 ETH作为质押金额，与其他组件保持一致
    stake_amount = Web3.to_wei(1, 'ether')
    task_id = demo["honest_client"].register_task(task_hash, stake_amount)
    print(f"✓ 任务已注册! Task ID: {task_id}")
    
    time.sleep(1)
    
    print("\n📤 恶意节点抢先提交错误结果到链上...")
    tx_hash = demo["malicious_client"].submit_result(task_id, malicious_result_hash)
    print(f"⚠️  恶意结果已提交! TX: {tx_hash}")
    print(f"   链上现在存储的是错误结果: {malicious_result_hash.hex()[:16]}...")
    
    time.sleep(1)
    
    print("\n🛡️  诚实节点检测到链上结果不正确!")
    honest_result_hash = demo["honest_runner"].compute_result_hash(honest_result)
    print(f"   正确结果应该是: {honest_result_hash.hex()[:16]}...")
    print(f"   但链上存储的是: {malicious_result_hash.hex()[:16]}...")
    print("   诚实节点准备发起挑战...")
    
    return task_id, input_text, honest_result_hash, malicious_result_hash


def scene2_malicious_challenge(demo, task_id, input_text, correct_result_hash, malicious_result_hash):
    """Scene 2: Honest node challenges malicious result"""
    print_step(2, "第二幕：诚实节点挑战 - 纠正恶意结果")
    
    print(f"🛡️  诚实节点检测到任务 {task_id} 的链上结果不正确")
    print(f"   链上存储的（恶意）结果: {malicious_result_hash.hex()[:16]}...")
    print(f"   诚实节点认为正确结果: {correct_result_hash.hex()[:16]}...")
    
    print("\n⚔️  诚实节点发起链上挑战...")
    print("   挑战者（诚实节点）声称正确结果应该是:", correct_result_hash.hex()[:16])
    print("   链上当前结果（恶意节点提交）:", malicious_result_hash.hex()[:16])
    
    # 重要: challenge_result 要求 claimedResultHash != task.resultHash
    # 现在链上存储的是恶意结果，诚实节点声称正确结果，所以可以创建挑战
    challenge_id = demo["honest_client"].challenge_result(task_id, correct_result_hash)
    print(f"✓ 挑战已创建! Challenge ID: {challenge_id}")
    
    return challenge_id


def scene3_jury_settlement(demo, challenge_id, task_id, input_text, correct_result_hash):
    """Scene 3: Jury settlement"""
    print_step(3, "第三幕：陪审团裁决 - 链上验证与结算")
    
    print("🎯 获取被选中的陪审团节点...")
    time.sleep(1)
    
    # 从链上获取实际被选中的陪审团地址
    try:
        selected_juror_addresses = demo["honest_client"].judge.functions.getChallengeJurors(challenge_id).call()
        print(f"✓ 链上选中的陪审团 ({len(selected_juror_addresses)} 个):")
        for i, juror_addr in enumerate(selected_juror_addresses, 1):
            print(f"   陪审团{i}: {juror_addr}")
    except Exception as e:
        print(f"⚠️  无法获取陪审团列表: {e}")
        print("   使用默认陪审团账户...")
        selected_juror_addresses = []
    
    # 创建地址到账户名的映射
    address_to_account = {}
    for name, account_info in demo['accounts'].items():
        if name.startswith('juror'):
            address_to_account[account_info['address'].lower()] = name
    
    # 找到对应的账户
    jurors_to_vote = []
    for juror_addr in selected_juror_addresses:
        juror_addr_lower = juror_addr.lower()
        if juror_addr_lower in address_to_account:
            jurors_to_vote.append(address_to_account[juror_addr_lower])
        else:
            print(f"⚠️  警告: 选中的陪审团地址 {juror_addr} 不在demo账户中")
    
    if not jurors_to_vote:
        print("❌ 错误: 没有找到匹配的陪审团账户!")
        print("   请确保 register_jurors.py 注册的陪审团地址与demo账户一致")
        return
    
    print(f"\n📊 陪审团节点本地运行验证并提交投票...")
    time.sleep(1)
    
    votes = []
    for i, juror_name in enumerate(jurors_to_vote, 1):
        print(f"\n   陪审团{i} ({juror_name}) 验证中...")
        juror_client = VACPClient(
            demo["honest_client"].w3.provider.endpoint_uri,
            demo["honest_client"].registry_address,
            demo["honest_client"].judge_address,
            demo["accounts"][juror_name]["private_key"]
        )
        juror_runner = AgentRunner()
        juror_handler = ChallengeHandler(juror_client, juror_runner)
        
        # 验证结果
        result = juror_runner.run(input_text)
        result_hash = juror_runner.compute_result_hash(result)
        
        # 获取挑战信息，比较结果哈希
        challenge_info = juror_client.judge.functions.getChallenge(challenge_id).call()
        task = juror_client.get_task(task_id)
        
        # 判断：如果验证的结果哈希与挑战者声称的一致，支持挑战者
        # 挑战者声称的是正确结果（correct_result_hash）
        # 链上存储的是恶意结果（malicious_result_hash）
        # 验证结果应该是正确结果
        challenger_correct = (result_hash == correct_result_hash)
        
        if challenger_correct:
            vote = "支持挑战者"
            print(f"   ✓ 验证结果: 挑战者正确（结果哈希匹配）")
        else:
            vote = "支持提交者"
            print(f"   ⚠️  验证结果: 提交者正确")
        
        # 真正提交投票到链上
        print(f"   📤 提交投票到链上...")
        try:
            tx_hash = juror_handler.vote_as_juror(challenge_id, task_id, input_text)
            print(f"   ✓ 投票已提交! TX: {tx_hash[:16]}...")
            votes.append(vote)
        except Exception as e:
            print(f"   ❌ 投票失败: {e}")
            # 继续处理其他陪审团
    
    print(f"\n📈 投票结果: {votes.count('支持挑战者')} 支持挑战者, {votes.count('支持提交者')} 支持提交者")
    
    # 检查挑战状态
    time.sleep(1)
    try:
        challenge_info = demo["honest_client"].judge.functions.getChallenge(challenge_id).call()
        status_map = ['Pending', 'Voting', 'Settled']
        current_status = status_map[challenge_info[3]] if challenge_info[3] < len(status_map) else 'Unknown'
        
        print(f"\n⚖️  挑战状态: {current_status}")
        print(f"   投票统计: {challenge_info[4]} 支持挑战者, {challenge_info[5]} 支持提交者")
        
        if current_status == 'Settled':
            print("\n✓ 挑战已结算!")
            print("✓ 恶意节点A的质押金被罚没")
            print("✓ 资金分配:")
            print("   - 挑战者(诚实节点): 70%")
            print("   - 陪审团节点: 30% (平均分配)")
        else:
            print(f"\n⚠️  挑战仍在 {current_status} 状态")
            print(f"   需要所有 {challenge_info[4] + challenge_info[5]}/3 个陪审团投票")
    except Exception as e:
        print(f"\n⚠️  无法获取挑战状态: {e}")


def main():
    """Main demo function"""
    # Configuration - UPDATE THESE ADDRESSES AFTER DEPLOYMENT
    RPC_URL = "http://localhost:8545"
    REGISTRY_ADDRESS = "0x5FbDB2315678afecb367f032d93F642f64180aa3"  # TODO: 替换为部署后的VACPRegistry地址
    JUDGE_ADDRESS = "0xe7f1725E7734CE288F8367e1Bb143E90bb3F0512"     # TODO: 替换为部署后的VACPJudge地址
    
    # 检查地址是否已更新（简单检查，不是默认值）
    if not REGISTRY_ADDRESS or not JUDGE_ADDRESS or len(REGISTRY_ADDRESS) < 10 or len(JUDGE_ADDRESS) < 10:
        print("⚠️  错误: 请先部署智能合约并更新 REGISTRY_ADDRESS 和 JUDGE_ADDRESS")
        print("")
        print("部署命令:")
        print("  cd contracts")
        print("  forge script script/Deploy.s.sol --rpc-url http://localhost:8545 --broadcast --private-key 0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80")
        print("")
        print("然后更新 demo/demo.py 中的地址")
        return
    
    # Create demo accounts
    accounts = create_accounts()
    
    # Setup
    demo = setup_demo(RPC_URL, REGISTRY_ADDRESS, JUDGE_ADDRESS, accounts)
    
    # Scene 1
    task_id, input_text, correct_result_hash, malicious_result_hash = scene1_normal_submission(demo)
    
    time.sleep(2)
    
    # Scene 2
    challenge_id = scene2_malicious_challenge(demo, task_id, input_text, correct_result_hash, malicious_result_hash)
    
    time.sleep(2)
    
    # Scene 3
    scene3_jury_settlement(demo, challenge_id, task_id, input_text, correct_result_hash)
    
    # Conclusion
    print_header("演示完成")
    print("✓ VACP协议成功验证了AI结果的正确性")
    print("✓ 恶意行为被经济惩罚机制阻止")
    print("✓ 诚实节点获得奖励")
    print("\n这就是VACP: 让AI在区块链上可验证、抗审查！")


if __name__ == "__main__":
    main()