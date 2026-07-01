"""
VACP Backend 配置管理模块
从 .env 文件或环境变量加载配置
"""

import os
from pathlib import Path

# 获取backend目录的绝对路径
BACKEND_DIR = Path(__file__).parent.resolve()
ENV_FILE = BACKEND_DIR / '.env'

def load_env_file():
    """从 .env 文件加载环境变量"""
    if ENV_FILE.exists():
        print(f"[CONFIG] 从文件加载配置: {ENV_FILE}")
        with open(ENV_FILE, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                # 跳过空行和注释
                if not line or line.startswith('#'):
                    continue
                # 解析 KEY=VALUE 格式
                if '=' in line:
                    key, value = line.split('=', 1)
                    key = key.strip()
                    value = value.strip().strip('"').strip("'")
                    # 如果环境变量未设置，则设置它
                    if key and not os.environ.get(key):
                        os.environ[key] = value
    else:
        print(f"[CONFIG] 配置文件不存在: {ENV_FILE}")
        print(f"[CONFIG] 提示: 复制 backend/.env.example 为 backend/.env 并填入你的配置")

# 加载 .env 文件
load_env_file()

# ============================================
# API 配置
# ============================================
OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY', '')
OPENAI_BASE_URL = os.environ.get('OPENAI_BASE_URL', 'https://api.chatanywhere.org/v1')

# ============================================
# 区块链配置
# ============================================
RPC_URL = os.environ.get('RPC_URL', 'http://localhost:8545')
REGISTRY_ADDRESS = os.environ.get('REGISTRY_ADDRESS', '0x5FbDB2315678afecb367f032d93F642f64180aa3')
JUDGE_ADDRESS = os.environ.get('JUDGE_ADDRESS', '0xe7f1725E7734CE288F8367e1Bb143E90bb3F0512')

# ============================================
# 服务器配置
# ============================================
SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
FLASK_ENV = os.environ.get('FLASK_ENV', 'development')
FLASK_DEBUG = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'

# ============================================
# 自动结算配置
# ============================================
AUTO_SETTLE_ENABLED = os.environ.get('AUTO_SETTLE_ENABLED', 'true').lower() == 'true'
AUTO_SETTLE_INTERVAL = int(os.environ.get('AUTO_SETTLE_INTERVAL', '5'))

# ============================================
# 验证配置
# ============================================
def validate_config():
    """验证配置是否完整"""
    warnings = []
    
    if not OPENAI_API_KEY or OPENAI_API_KEY == 'YOUR_OPENAI_API_KEY':
        warnings.append("⚠️  OPENAI_API_KEY 未配置，AI分析功能将不可用")
        warnings.append("   请在 backend/.env 文件中设置 OPENAI_API_KEY")
    
    if not RPC_URL:
        warnings.append("⚠️  RPC_URL 未配置")
    
    if warnings:
        print("\n[CONFIG] 配置检查:")
        for warning in warnings:
            print(f"  {warning}")
        print()
    
    return len(warnings) == 0

# 启动时验证配置
if __name__ == '__main__':
    validate_config()
    print("\n[CONFIG] 当前配置:")
    print(f"  OPENAI_API_KEY: {'已设置' if OPENAI_API_KEY and OPENAI_API_KEY != 'YOUR_OPENAI_API_KEY' else '未设置'}")
    print(f"  OPENAI_BASE_URL: {OPENAI_BASE_URL}")
    print(f"  RPC_URL: {RPC_URL}")
    print(f"  REGISTRY_ADDRESS: {REGISTRY_ADDRESS}")
    print(f"  JUDGE_ADDRESS: {JUDGE_ADDRESS}")
    print(f"  AUTO_SETTLE_ENABLED: {AUTO_SETTLE_ENABLED}")

