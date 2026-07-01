#!/usr/bin/env python3
"""
VACP 智能合约部署脚本 (纯 Python)

这个脚本会：
1. 使用 py-solc-x 编译 Solidity 合约
2. 使用 web3.py 部署合约到 Anvil

使用方法：
    python deploy_contracts.py

前置要求：
    1. Anvil 正在运行 (在另一个终端运行: anvil)
    2. 安装依赖: pip install py-solc-x web3
"""

import os
import sys
import json
from pathlib import Path

# 检查并安装 py-solc-x
try:
    import solcx
except ImportError:
    print("正在安装 py-solc-x...")
    os.system(f"{sys.executable} -m pip install py-solc-x")
    import solcx

from web3 import Web3
from eth_account import Account

# 配置
RPC_URL = "http://localhost:8545"
# Anvil 默认账户 (有大量 ETH)
DEPLOYER_PRIVATE_KEY = "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80"
DEPLOYER_ADDRESS = "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266"


def install_solc():
    """安装 Solidity 编译器"""
    print("检查 Solidity 编译器...")
    try:
        # 尝试获取已安装的版本
        versions = solcx.get_installed_solc_versions()
        if not versions or all(v < solcx.Version("0.8.20") for v in versions):
            print("安装 Solidity 编译器 0.8.20...")
            solcx.install_solc("0.8.20")
        solcx.set_solc_version("0.8.20")
        print(f"✓ 使用 Solidity 版本: {solcx.get_solc_version()}")
    except Exception as e:
        print(f"安装 Solidity 编译器失败: {e}")
        print("尝试安装...")
        solcx.install_solc("0.8.20")
        solcx.set_solc_version("0.8.20")


def compile_contracts():
    """编译智能合约"""
    print("\n编译智能合约...")
    
    contracts_dir = Path(__file__).parent / "contracts"
    
    # 读取合约源代码
    registry_path = contracts_dir / "VACPRegistry.sol"
    judge_path = contracts_dir / "VACPJudge.sol"
    
    if not registry_path.exists():
        raise FileNotFoundError(f"找不到合约文件: {registry_path}")
    if not judge_path.exists():
        raise FileNotFoundError(f"找不到合约文件: {judge_path}")
    
    # 使用 compile_files 方法，支持 import
    compiled = solcx.compile_files(
        [str(registry_path), str(judge_path)],
        output_values=["abi", "bin"],
        solc_version="0.8.20",
        base_path=str(contracts_dir),
        allow_paths=[str(contracts_dir)]
    )
    
    # 提取编译结果 - 查找正确的 key
    registry_contract = None
    judge_contract = None
    
    for key, value in compiled.items():
        if 'VACPRegistry' in key:
            registry_contract = value
        elif 'VACPJudge' in key:
            judge_contract = value
    
    if not registry_contract or not judge_contract:
        print(f"编译结果 keys: {list(compiled.keys())}")
        raise Exception("无法找到编译后的合约")
    
    print("✓ 合约编译成功!")
    
    return {
        'registry': {
            'abi': registry_contract['abi'],
            'bytecode': registry_contract['bin']
        },
        'judge': {
            'abi': judge_contract['abi'],
            'bytecode': judge_contract['bin']
        }
    }


def deploy_contracts(w3, contracts, account):
    """部署合约到区块链"""
    print("\n部署合约...")
    
    # 1. 部署 VACPRegistry
    print("  部署 VACPRegistry...")
    Registry = w3.eth.contract(
        abi=contracts['registry']['abi'],
        bytecode=contracts['registry']['bytecode']
    )
    
    # 构建交易
    nonce = w3.eth.get_transaction_count(account.address)
    tx = Registry.constructor().build_transaction({
        'from': account.address,
        'nonce': nonce,
        'gas': 3000000,
        'gasPrice': w3.eth.gas_price
    })
    
    # 签名并发送
    signed_tx = account.sign_transaction(tx)
    tx_hash = w3.eth.send_raw_transaction(signed_tx.rawTransaction)
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    
    registry_address = receipt.contractAddress
    print(f"  ✓ VACPRegistry 部署成功: {registry_address}")
    
    # 2. 部署 VACPJudge
    print("  部署 VACPJudge...")
    Judge = w3.eth.contract(
        abi=contracts['judge']['abi'],
        bytecode=contracts['judge']['bytecode']
    )
    
    nonce = w3.eth.get_transaction_count(account.address)
    tx = Judge.constructor(registry_address).build_transaction({
        'from': account.address,
        'nonce': nonce,
        'gas': 4000000,
        'gasPrice': w3.eth.gas_price
    })
    
    signed_tx = account.sign_transaction(tx)
    tx_hash = w3.eth.send_raw_transaction(signed_tx.rawTransaction)
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    
    judge_address = receipt.contractAddress
    print(f"  ✓ VACPJudge 部署成功: {judge_address}")
    
    # 3. 设置 Registry 的 Judge 地址
    print("  配置 Registry -> Judge 关联...")
    registry = w3.eth.contract(address=registry_address, abi=contracts['registry']['abi'])
    
    nonce = w3.eth.get_transaction_count(account.address)
    tx = registry.functions.setJudgeContract(judge_address).build_transaction({
        'from': account.address,
        'nonce': nonce,
        'gas': 100000,
        'gasPrice': w3.eth.gas_price
    })
    
    signed_tx = account.sign_transaction(tx)
    tx_hash = w3.eth.send_raw_transaction(signed_tx.rawTransaction)
    w3.eth.wait_for_transaction_receipt(tx_hash)
    print("  ✓ 关联配置成功!")
    
    return registry_address, judge_address


def update_backend_config(registry_address, judge_address):
    """自动更新后端配置文件中的合约地址"""
    backend_app_path = Path(__file__).parent / "backend" / "app.py"
    
    if not backend_app_path.exists():
        print(f"  ⚠️ 找不到后端配置文件: {backend_app_path}")
        return
    
    content = backend_app_path.read_text(encoding='utf-8')
    
    # 替换 Registry 地址
    import re
    content = re.sub(
        r"REGISTRY_ADDRESS = os\.environ\.get\('REGISTRY_ADDRESS', '[^']+'\)",
        f"REGISTRY_ADDRESS = os.environ.get('REGISTRY_ADDRESS', '{registry_address}')",
        content
    )
    
    # 替换 Judge 地址
    content = re.sub(
        r"JUDGE_ADDRESS = os\.environ\.get\('JUDGE_ADDRESS', '[^']+'\)",
        f"JUDGE_ADDRESS = os.environ.get('JUDGE_ADDRESS', '{judge_address}')",
        content
    )
    
    backend_app_path.write_text(content, encoding='utf-8')
    print(f"  ✓ 已更新 backend/app.py")


def clear_old_data():
    """清空旧的任务数据"""
    data_dir = Path(__file__).parent / "backend" / "data"
    
    if not data_dir.exists():
        return
    
    files_to_clear = ["task_inputs.json", "task_results.json", "deleted_tasks.json"]
    
    for filename in files_to_clear:
        filepath = data_dir / filename
        if filepath.exists():
            filepath.write_text("{}", encoding='utf-8')
            print(f"  ✓ 已清空 {filename}")


def main():
    print("=" * 60)
    print("  VACP 智能合约部署脚本")
    print("=" * 60)
    
    # 1. 连接到 Anvil
    print("\n连接到 Anvil...")
    w3 = Web3(Web3.HTTPProvider(RPC_URL))
    
    if not w3.is_connected():
        print("❌ 无法连接到 Anvil!")
        print("")
        print("请先启动 Anvil:")
        print("  1. 打开一个新的 PowerShell 窗口")
        print("  2. 运行: anvil")
        print("  3. 保持窗口打开，然后重新运行这个脚本")
        return
    
    print(f"✓ 已连接到 Anvil (区块高度: {w3.eth.block_number})")
    
    # 2. 设置部署账户
    account = Account.from_key(DEPLOYER_PRIVATE_KEY)
    balance = w3.eth.get_balance(account.address)
    print(f"✓ 部署账户: {account.address}")
    print(f"  余额: {Web3.from_wei(balance, 'ether')} ETH")
    
    # 3. 安装 Solidity 编译器
    install_solc()
    
    # 4. 编译合约
    contracts = compile_contracts()
    
    # 5. 部署合约
    registry_address, judge_address = deploy_contracts(w3, contracts, account)
    
    # 6. 自动更新后端配置
    print("\n🔧 自动更新后端配置...")
    update_backend_config(registry_address, judge_address)
    
    # 7. 清空旧数据
    print("\n🗑️ 清空旧任务数据...")
    clear_old_data()
    
    # 8. 输出结果
    print("\n" + "=" * 60)
    print("  ✅ 部署完成!")
    print("=" * 60)
    print(f"\n📋 合约地址:")
    print(f"   Registry: {registry_address}")
    print(f"   Judge:    {judge_address}")
    
    print("\n📌 下一步:")
    print("   1. 重启后端: cd backend && python app.py")
    print("   2. 刷新前端页面 (按 F5)")
    print("   3. 发布留言测试!")
    print("\n✅ 配置已自动更新，直接重启后端即可！")


if __name__ == "__main__":
    main()

