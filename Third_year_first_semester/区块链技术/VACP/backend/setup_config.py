#!/usr/bin/env python3
"""
VACP Backend 配置设置脚本
帮助用户创建和配置 .env 文件
"""

import os
from pathlib import Path

BACKEND_DIR = Path(__file__).parent.resolve()
ENV_EXAMPLE = BACKEND_DIR / '.env.example'
ENV_FILE = BACKEND_DIR / '.env'

def create_env_file():
    """创建 .env 文件"""
    if ENV_FILE.exists():
        print(f"⚠️  {ENV_FILE} 文件已存在")
        response = input("是否覆盖？(y/N): ").strip().lower()
        if response != 'y':
            print("已取消")
            return False
    
    if not ENV_EXAMPLE.exists():
        print(f"❌ 错误: {ENV_EXAMPLE} 文件不存在")
        return False
    
    # 读取示例文件
    with open(ENV_EXAMPLE, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 写入 .env 文件
    with open(ENV_FILE, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"✓ 已创建 {ENV_FILE}")
    return True

def prompt_api_key():
    """提示用户输入 API Key"""
    print("\n" + "="*60)
    print("  OpenAI API Key 配置")
    print("="*60)
    print("\n请选择获取 API Key 的方式：")
    print("1. 使用 OpenAI 官方 API (https://platform.openai.com/api-keys)")
    print("2. 使用代理服务 ChatAnywhere (https://api.chatanywhere.org) - 推荐")
    print("3. 稍后手动配置")
    
    choice = input("\n请选择 (1/2/3): ").strip()
    
    if choice == '3':
        print("\n提示: 编辑 backend/.env 文件，设置 OPENAI_API_KEY")
        return None
    
    api_key = input("\n请输入你的 API Key: ").strip()
    
    if not api_key:
        print("⚠️  API Key 为空，将使用默认值")
        return None
    
    if not api_key.startswith('sk-'):
        print("⚠️  警告: API Key 格式可能不正确（通常以 'sk-' 开头）")
        confirm = input("是否继续？(y/N): ").strip().lower()
        if confirm != 'y':
            return None
    
    return api_key

def update_env_file(api_key=None):
    """更新 .env 文件中的 API Key"""
    if not ENV_FILE.exists():
        print(f"❌ 错误: {ENV_FILE} 文件不存在")
        return False
    
    # 读取文件
    with open(ENV_FILE, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # 更新 API Key
    updated = False
    for i, line in enumerate(lines):
        if line.startswith('OPENAI_API_KEY='):
            if api_key:
                lines[i] = f'OPENAI_API_KEY={api_key}\n'
                updated = True
            break
    
    # 写入文件
    with open(ENV_FILE, 'w', encoding='utf-8') as f:
        f.writelines(lines)
    
    if updated and api_key:
        print(f"✓ 已更新 OPENAI_API_KEY")
    elif not api_key:
        print("⚠️  未设置 API Key，请稍后手动编辑 .env 文件")
    
    return True

def main():
    print("="*60)
    print("  VACP Backend 配置设置")
    print("="*60)
    print()
    
    # 创建 .env 文件
    if not create_env_file():
        return
    
    # 提示输入 API Key
    api_key = prompt_api_key()
    
    # 更新配置
    if api_key:
        update_env_file(api_key)
    
    print("\n" + "="*60)
    print("  配置完成！")
    print("="*60)
    print(f"\n配置文件位置: {ENV_FILE}")
    print("\n提示:")
    print("1. 可以随时编辑 .env 文件修改配置")
    print("2. 修改配置后需要重启后端服务器")
    print("3. .env 文件包含敏感信息，不要提交到 Git")
    print("\n下一步: 运行 'python app.py' 启动后端服务器")

if __name__ == '__main__':
    main()

