#!/bin/bash
# 部署VACP智能合约到Anvil
# 在WSL中运行: bash deploy_contracts.sh

echo "========================================"
echo "  部署VACP智能合约"
echo "========================================"
echo ""

# 检查Anvil是否运行
if ! curl -s -X POST http://localhost:8545 \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"eth_blockNumber","params":[],"id":1}' > /dev/null 2>&1; then
    echo "❌ 错误: Anvil未运行"
    echo "请先启动Anvil: anvil"
    exit 1
fi

echo "✅ Anvil正在运行"
echo ""

# 切换到contracts目录
cd "$(dirname "$0")/contracts" || exit 1

# 检查forge是否安装
if ! command -v forge &> /dev/null; then
    echo "❌ 错误: forge命令未找到"
    echo "请安装Foundry: curl -L https://foundry.paradigm.xyz | bash"
    exit 1
fi

echo "📦 编译合约..."
forge build

if [ $? -ne 0 ]; then
    echo "❌ 编译失败"
    exit 1
fi

echo ""
echo "🚀 部署合约..."
echo ""

# 部署合约
forge script script/Deploy.s.sol \
  --rpc-url http://localhost:8545 \
  --broadcast \
  --private-key 0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80 \
  --sender 0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266

echo ""
echo "========================================"
echo "  部署完成！"
echo "========================================"
echo ""
echo "合约地址（Anvil默认地址）:"
echo "  Registry: 0x5FbDB2315678afecb367f032d93F642f64180aa3"
echo "  Judge:    0xe7f1725E7734CE288F8367e1Bb143E90bb3F0512"
echo ""

