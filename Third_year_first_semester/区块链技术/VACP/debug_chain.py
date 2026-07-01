"""
调试脚本：检查区块链和合约状态
"""
import os
import re
from pathlib import Path
from web3 import Web3

def get_contract_addresses():
    """从 backend/app.py 读取合约地址"""
    app_path = Path(__file__).parent / "backend" / "app.py"
    content = app_path.read_text(encoding='utf-8')
    
    match = re.search(r"REGISTRY_ADDRESS = os\.environ\.get\('REGISTRY_ADDRESS', '([^']+)'\)", content)
    registry = match.group(1) if match else None
    
    match = re.search(r"JUDGE_ADDRESS = os\.environ\.get\('JUDGE_ADDRESS', '([^']+)'\)", content)
    judge = match.group(1) if match else None
    
    return registry, judge

def main():
    print("=" * 60)
    print("  🔍 VACP 调试工具")
    print("=" * 60)
    
    # 连接
    w3 = Web3(Web3.HTTPProvider("http://localhost:8545"))
    
    if not w3.is_connected():
        print("\n❌ 无法连接到 Anvil！请确保 Anvil 正在运行。")
        return
    
    print(f"\n✅ 已连接到 Anvil")
    print(f"   区块高度: {w3.eth.block_number}")
    
    # 获取合约地址
    registry_addr, judge_addr = get_contract_addresses()
    print(f"\n📋 配置的合约地址:")
    print(f"   Registry: {registry_addr}")
    print(f"   Judge:    {judge_addr}")
    
    # 检查合约是否存在
    print(f"\n🔍 检查合约是否部署:")
    
    registry_code = w3.eth.get_code(Web3.to_checksum_address(registry_addr))
    judge_code = w3.eth.get_code(Web3.to_checksum_address(judge_addr))
    
    if registry_code == b'':
        print(f"   ❌ Registry 合约不存在！")
        print(f"      请运行: python deploy_contracts.py")
        return
    else:
        print(f"   ✅ Registry 合约已部署")
    
    if judge_code == b'':
        print(f"   ❌ Judge 合约不存在！")
        print(f"      请运行: python deploy_contracts.py")
        return
    else:
        print(f"   ✅ Judge 合约已部署")
    
    # 检查合约余额
    registry_balance = w3.eth.get_balance(Web3.to_checksum_address(registry_addr))
    judge_balance = w3.eth.get_balance(Web3.to_checksum_address(judge_addr))
    
    print(f"\n💰 合约余额:")
    print(f"   Registry: {Web3.from_wei(registry_balance, 'ether')} ETH")
    print(f"   Judge:    {Web3.from_wei(judge_balance, 'ether')} ETH")
    
    # 使用 ABI 调用合约
    registry_abi = [
        {"inputs": [], "name": "taskCount", "outputs": [{"type": "uint256"}], "stateMutability": "view", "type": "function"},
        {"inputs": [{"type": "uint256"}], "name": "getTask", "outputs": [
            {"type": "bytes32"}, {"type": "address"}, {"type": "uint256"}, {"type": "uint8"},
            {"type": "uint256"}, {"type": "bytes32"}, {"type": "address"}, {"type": "uint256"}
        ], "stateMutability": "view", "type": "function"}
    ]
    
    judge_abi = [
        {"inputs": [], "name": "challengeCount", "outputs": [{"type": "uint256"}], "stateMutability": "view", "type": "function"},
        {"inputs": [], "name": "jurorPool", "outputs": [{"type": "uint256"}], "stateMutability": "view", "type": "function"},
    ]
    
    registry = w3.eth.contract(address=Web3.to_checksum_address(registry_addr), abi=registry_abi)
    judge = w3.eth.contract(address=Web3.to_checksum_address(judge_addr), abi=judge_abi)
    
    # 任务数量
    try:
        task_count = registry.functions.taskCount().call()
        print(f"\n📊 任务统计:")
        print(f"   任务总数: {task_count}")
        
        # 列出所有任务
        for i in range(task_count):
            task = registry.functions.getTask(i).call()
            stake_eth = Web3.from_wei(task[2], 'ether')
            status_names = {0: "Registered", 1: "Executed", 2: "Challenged", 3: "Settled"}
            status = status_names.get(task[3], f"Unknown({task[3]})")
            print(f"\n   任务 #{i}:")
            print(f"      提交者: {task[1][:10]}...")
            print(f"      质押金额: {stake_eth} ETH {'⚠️ 零!' if stake_eth == 0 else '✅'}")
            print(f"      状态: {status}")
    except Exception as e:
        print(f"   ❌ 无法读取任务: {e}")
    
    # 陪审团数量
    try:
        juror_count = judge.functions.jurorPool().call()
        print(f"\n👥 陪审团数量: {juror_count}")
        if juror_count < 3:
            print(f"   ⚠️ 陪审团不足3人！请运行: python register_jurors.py")
    except Exception as e:
        print(f"   ❌ 无法读取陪审团: {e}")
    
    # 挑战数量
    try:
        challenge_count = judge.functions.challengeCount().call()
        print(f"\n⚔️ 挑战总数: {challenge_count}")
    except Exception as e:
        print(f"   ❌ 无法读取挑战: {e}")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    main()

