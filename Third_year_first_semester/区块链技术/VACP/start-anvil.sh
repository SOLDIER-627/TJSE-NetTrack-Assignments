#!/bin/bash
# 启动Anvil脚本
# 在WSL中运行: bash start-anvil.sh

echo "========================================"
echo "  启动Anvil本地网络"
echo "========================================"
echo ""

# 检查是否已运行
if pgrep -f anvil > /dev/null; then
    echo "⚠ Anvil已经在运行"
    echo ""
    echo "如果无法连接，尝试："
    echo "  1. 停止现有进程: pkill -f anvil"
    echo "  2. 重新运行此脚本"
    exit 0
fi

echo "启动Anvil..."
echo ""
echo "Anvil将在以下地址运行:"
echo "  RPC URL: http://127.0.0.1:8545"
echo ""
echo "按 Ctrl+C 停止Anvil"
echo ""
echo "========================================"
echo ""

# 启动Anvil
anvil

