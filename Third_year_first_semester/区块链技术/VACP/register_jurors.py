#!/usr/bin/env python3
"""
一键注册陪审团节点脚本
运行: python register_jurors.py
"""

import os
import re
from pathlib import Path
from agentkit import VACPClient
from web3 import Web3


def get_contract_addresses():
    """从 backend/app.py 读取合约地址"""
    app_path = Path(__file__).parent / "backend" / "app.py"
    
    if not app_path.exists():
        raise FileNotFoundError("找不到 backend/app.py")
    
    content = app_path.read_text(encoding='utf-8')
    
    # 提取 REGISTRY_ADDRESS
    match = re.search(r"REGISTRY_ADDRESS = os\.environ\.get\('REGISTRY_ADDRESS', '([^']+)'\)", content)
    if not match:
        raise ValueError("无法从 backend/app.py 提取 REGISTRY_ADDRESS")
    registry = match.group(1)
    
    # 提取 JUDGE_ADDRESS
    match = re.search(r"JUDGE_ADDRESS = os\.environ\.get\('JUDGE_ADDRESS', '([^']+)'\)", content)
    if not match:
        raise ValueError("无法从 backend/app.py 提取 JUDGE_ADDRESS")
    judge = match.group(1)
    
    return registry, judge


# 自动从 backend/app.py 读取合约地址
try:
    REGISTRY_ADDRESS, JUDGE_ADDRESS = get_contract_addresses()
    print(f"📋 自动读取合约地址:")
    print(f"   Registry: {REGISTRY_ADDRESS}")
    print(f"   Judge:    {JUDGE_ADDRESS}")
except Exception as e:
    print(f"⚠️ 无法自动读取合约地址: {e}")
    REGISTRY_ADDRESS = "0x5FbDB2315678afecb367f032d93F642f64180aa3"
    JUDGE_ADDRESS = "0xe7f1725E7734CE288F8367e1Bb143E90bb3F0512"

# Anvil的测试账户私钥（前8个）
ANVIL_ACCOUNTS = [
    "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80",  # Account 0
    "0x59c6995e998f97a5a0044966f0945389dc9e86dae88c7a8412f4603b6b78690d",  # Account 1
    "0x5de4111afa1a4b94908f83103eb1f1706367c2e68ca870fc3fb9a804cdab365a",  # Account 2
    "0x7c852118294e51e653712a81e05800f419141751be58f605c371e15141b007a6",  # Account 3
    "0x47e179ec197488593b187f80a00eb0da91f1b9d0b13f8733639f19c30a34926a",  # Account 4
    "0x8b3a350cf5c34c9194ca85829a2df0ec3153be0318b5e2d3348e872092edffba",  # Account 5
    "0x92db14e403b83dfe3df233f83dfa3a0d7096f21ca9b0d6d6b8d88b2b4ec1564e",  # Account 6
    "0x4bbbf85ce3377467afe5d46f804f221813b2bb87f24d81f60f1fcdbf7cbf4356",  # Account 7
]


def main():
    if REGISTRY_ADDRESS == "0x..." or JUDGE_ADDRESS == "0x...":
        print("⚠️  错误: 请先更新 REGISTRY_ADDRESS 和 JUDGE_ADDRESS")
        print("")
        print("编辑 register_jurors.py 文件，更新地址")
        return

    print("=" * 60)
    print("  注册陪审团节点")
    print("=" * 60)
    print("")

    success_count = 0

    for i, private_key in enumerate(ANVIL_ACCOUNTS, 1):
        try:
            print(f"注册陪审团节点 {i}...")
            client = VACPClient(
                "http://localhost:8545",
                REGISTRY_ADDRESS,
                JUDGE_ADDRESS,
                private_key
            )
            client.register_as_juror(Web3.to_wei(0.01, 'ether'))
            print(f"✓ 陪审团节点 {i} 注册成功")
            success_count += 1
        except Exception as e:
            if "Already registered" in str(e):
                print(f"⚠️ 陪审团节点 {i} 已经注册: {e}")
                success_count += 1  # 仍然计为成功
            else:
                print(f"✗ 陪审团节点 {i} 注册失败: {e}")

    print("")
    print("=" * 60)
    if success_count == len(ANVIL_ACCOUNTS):
        print("✅ 所有陪审团节点注册成功！")
    else:
        print(f"⚠️  成功注册 {success_count}/{len(ANVIL_ACCOUNTS)} 个节点")
    print("=" * 60)
    print("")
    print("下一步: 运行演示脚本")
    print("  python demo/demo.py")


if __name__ == "__main__":
    main()