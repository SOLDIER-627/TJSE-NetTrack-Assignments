"""
VACP Backend API Server
提供区块链交互的RESTful API
"""

import sys
import os
import threading
import time
from pathlib import Path

# ============================================
# 加载配置模块（从 .env 文件加载配置）
# ============================================
# 直接导入同目录下的 config 模块
import config as config_module

# 使用配置模块中的值
OPENAI_API_KEY = config_module.OPENAI_API_KEY
OPENAI_BASE_URL = config_module.OPENAI_BASE_URL
RPC_URL = config_module.RPC_URL
REGISTRY_ADDRESS = config_module.REGISTRY_ADDRESS
JUDGE_ADDRESS = config_module.JUDGE_ADDRESS
SECRET_KEY = config_module.SECRET_KEY
AUTO_SETTLE_ENABLED = config_module.AUTO_SETTLE_ENABLED
AUTO_SETTLE_INTERVAL = config_module.AUTO_SETTLE_INTERVAL

# 设置环境变量（供其他模块使用）
os.environ['OPENAI_API_KEY'] = OPENAI_API_KEY
os.environ['OPENAI_BASE_URL'] = OPENAI_BASE_URL
# ============================================

# 添加项目根目录到Python路径，以便导入agentkit模块
# backend/app.py -> backend/ -> 项目根目录/
current_file = Path(__file__).resolve()  # 获取app.py的绝对路径
project_root = current_file.parent.parent  # 向上两级到项目根目录
project_root_str = str(project_root)

if project_root_str not in sys.path:
    sys.path.insert(0, project_root_str)
    print(f"[INFO] 已添加项目根目录到Python路径: {project_root_str}")

# 验证agentkit是否存在
agentkit_path = project_root / "agentkit"
if not agentkit_path.exists():
    print(f"[WARNING] 警告: agentkit目录不存在于 {agentkit_path}")
else:
    print(f"[INFO] 找到agentkit目录: {agentkit_path}")

from flask import Flask, request, jsonify, session
from flask_cors import CORS
from functools import wraps
import json
from web3 import Web3
from eth_account import Account
from calculate import calculate_info_complexity
import requests
from agentkit import VACPClient, AgentRunner, ChallengeHandler, MultiModelVoter, VotingStrategy, create_multi_model_voter

# 导入结算管理器
from backend.settlement.settlement_manager import SettlementManager

app = Flask(__name__)
app.secret_key = SECRET_KEY

# 配置session cookie，确保跨域请求能正确发送cookie
# 注意：对于localhost到localhost的跨域，Lax通常可以工作
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'  # Lax允许同站请求和顶级导航
app.config['SESSION_COOKIE_SECURE'] = False  # 本地开发使用HTTP
app.config['SESSION_COOKIE_NAME'] = 'vacp_session'
app.config['SESSION_COOKIE_DOMAIN'] = None  # 不设置domain，使用默认

# CORS配置：允许跨域请求并支持credentials
CORS(app, 
     supports_credentials=True, 
     origins=['http://localhost:3000', 'http://127.0.0.1:3000'],
     allow_headers=['Content-Type'],
     expose_headers=['Content-Type'])

# 配置（已从 config 模块加载，无需重复定义）

# Anvil默认账户（用于给新用户充值和自动结算）
ANVIL_DEFAULT_ACCOUNT = {
    'address': '0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266',
    'private_key': '0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80'
}

# 自动结算配置（已从 config 模块加载）
# AUTO_SETTLE_ENABLED, AUTO_SETTLE_INTERVAL 已在顶部从 config 模块导入

# JSON文件存储路径
DATA_DIR = Path(__file__).parent / 'data'
DATA_DIR.mkdir(exist_ok=True)
TASK_INPUTS_FILE = DATA_DIR / 'task_inputs.json'
USER_SESSIONS_FILE = DATA_DIR / 'user_sessions.json'
USER_ACCOUNTS_FILE = DATA_DIR / 'user_accounts.json'  # 用户名->私钥映射
TASK_RESULTS_FILE = DATA_DIR / 'task_results.json'  # 任务结果存储
DELETED_TASKS_FILE = DATA_DIR / 'deleted_tasks.json'  # 已删除的任务列表

def load_json_file(file_path, default={}):
    """从JSON文件加载数据"""
    try:
        if file_path.exists():
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # 如果是task_inputs，将字符串键转换为整数键
                if file_path == TASK_INPUTS_FILE:
                    return {int(k): v for k, v in data.items()}
                return data
        return default
    except Exception as e:
        print(f"[WARNING] 加载JSON文件失败 {file_path}: {e}")
        return default

def save_json_file(file_path, data):
    """保存数据到JSON文件"""
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"[ERROR] 保存JSON文件失败 {file_path}: {e}")
        return False

# 加载数据（启动时）
task_inputs_raw = load_json_file(TASK_INPUTS_FILE, {})
# 将字符串键转换为整数键（JSON文件中的键可能是字符串）
task_inputs = {}
for k, v in task_inputs_raw.items():
    try:
        # 如果键是字符串，转换为整数；如果已经是整数，直接使用
        task_id = int(k) if isinstance(k, str) else k
        task_inputs[task_id] = v
    except (ValueError, TypeError):
        # 如果无法转换，跳过这个键
        print(f"[WARNING] 跳过无效的任务ID: {k} (类型: {type(k).__name__})")
        continue

user_sessions = load_json_file(USER_SESSIONS_FILE, {})
user_accounts = load_json_file(USER_ACCOUNTS_FILE, {})  # 用户名->私钥映射
task_results = load_json_file(TASK_RESULTS_FILE, {})  # 任务结果
deleted_tasks = load_json_file(DELETED_TASKS_FILE, {})  # 已删除的任务 {task_id: {deleted_by, deleted_at, reason}}

# 调试信息：显示加载的任务输入文本
print(f"[INFO] 已加载任务输入文本: {len(task_inputs)} 个任务")
for task_id, input_text in sorted(task_inputs.items()):
    preview = input_text[:50] + "..." if len(input_text) > 50 else input_text
    print(f"   任务 #{task_id}: {preview}")

# 调试信息：显示加载的用户账户
print(f"[INFO] 已加载用户账户: {len(user_accounts)} 个")
for username in user_accounts.keys():
    account_data = user_accounts[username]
    address = account_data.get('address', 'N/A')
    print(f"   用户: {username} -> {address}")

# 初始化结算管理器
settlement_manager = SettlementManager(RPC_URL, REGISTRY_ADDRESS, JUDGE_ADDRESS, DATA_DIR)

# 自动结算锁，防止并发结算
auto_settle_lock = threading.Lock()
settled_challenges_cache = set()  # 缓存已结算的挑战ID，避免重复检查

def save_user_accounts():
    """保存用户账户到JSON文件"""
    return save_json_file(USER_ACCOUNTS_FILE, user_accounts)

def save_task_inputs():
    """保存任务输入文本到JSON文件"""
    return save_json_file(TASK_INPUTS_FILE, task_inputs)

def save_user_sessions():
    """保存用户会话到JSON文件"""
    return save_json_file(USER_SESSIONS_FILE, user_sessions)

def get_user_private_key(username):
    """根据用户名获取用户私钥"""
    if username in user_accounts:
        return user_accounts[username].get('private_key')
    return None

def require_auth(f):
    """要求用户已登录的装饰器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # 详细的调试信息
        print(f"\n[AUTH] 认证检查: {request.path}")
        print(f"   Method: {request.method}")
        print(f"   Origin: {request.headers.get('Origin', 'None')}")
        print(f"   Cookie header: {request.headers.get('Cookie', 'None')}")
        print(f"   Session keys: {list(session.keys())}")
        print(f"   Session content: {dict(session)}")
        
        user_id = session.get('user_id')
        
        # 调试信息
        if not user_id:
            print(f"[WARNING] 认证失败: session中没有user_id")
            print(f"   可能原因：")
            print(f"   1. Cookie未发送（检查浏览器Network标签）")
            print(f"   2. Session未设置（检查登录响应）")
            print(f"   3. Cookie被浏览器阻止")
        elif user_id not in user_sessions:
            print(f"[WARNING] 认证失败: user_id {user_id} 不在user_sessions中")
            print(f"   user_sessions keys: {list(user_sessions.keys())}")
        else:
            print(f"[SUCCESS] 认证成功: user_id = {user_id}")
        
        if not user_id or user_id not in user_sessions:
            return jsonify({'error': '未登录'}), 401
        return f(*args, **kwargs)
    return decorated_function

def get_user_client(user_id):
    """获取用户的VACP客户端"""
    if user_id not in user_sessions:
        raise ValueError('用户会话不存在')
    
    user_data = user_sessions[user_id]
    return VACPClient(
        RPC_URL,
        REGISTRY_ADDRESS,
        JUDGE_ADDRESS,
        user_data['private_key']
    )

@app.route('/api/health', methods=['GET'])
def health():
    """健康检查"""
    try:
        w3 = Web3(Web3.HTTPProvider(RPC_URL))
        connected = w3.is_connected()
        return jsonify({
            'status': 'ok',
            'blockchain_connected': connected,
            'registry_address': REGISTRY_ADDRESS,
            'judge_address': JUDGE_ADDRESS
        })
    except Exception as e:
        return jsonify({'status': 'error', 'error': str(e)}), 500

@app.route('/api/auth/register', methods=['POST'])
def register():
    """用户注册（使用用户名，自动生成私钥）"""
    try:
        data = request.json
        username = data.get('username', '').strip()
        
        if not username:
            return jsonify({'error': '用户名不能为空'}), 400
        
        # 检查用户名是否已存在
        if username in user_accounts:
            return jsonify({'error': '用户名已存在'}), 400
        
        # 生成新的私钥和账户
        account = Account.create()
        private_key = account.key.hex()
        address = account.address
        
        # 存储用户账户信息
        user_accounts[username] = {
            'private_key': private_key,
            'address': address,
            'created_at': str(Web3.to_hex(Web3.keccak(text=username)))  # 简单的创建时间标识
        }
        save_user_accounts()
        
        # 自动给新账户充值ETH（从Anvil默认账户转账）
        try:
            w3 = Web3(Web3.HTTPProvider(RPC_URL))
            if w3.is_connected():
                # 从Anvil默认账户转账10 ETH给新账户
                funder_account = Account.from_key(ANVIL_DEFAULT_ACCOUNT['private_key'])
                amount_wei = Web3.to_wei(10, 'ether')
                
                # 构建转账交易
                tx = {
                    'from': funder_account.address,
                    'to': address,
                    'value': amount_wei,
                    'gas': 21000,
                    'gasPrice': w3.eth.gas_price,
                    'nonce': w3.eth.get_transaction_count(funder_account.address)
                }
                
                # 签名并发送交易
                signed_tx = funder_account.sign_transaction(tx)
                tx_hash = w3.eth.send_raw_transaction(signed_tx.rawTransaction)
                receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
                
                if receipt.status == 1:
                    print(f"   [FUND] 已自动充值 10 ETH 到新账户")
                else:
                    print(f"   [WARNING] 充值交易失败，但账户已创建")
            else:
                print(f"   [WARNING] 无法连接到区块链，跳过自动充值")
        except Exception as e:
            print(f"   [WARNING] 自动充值失败: {e}，但账户已创建")
        
        print(f"\n[SUCCESS] 用户注册成功: {username}")
        print(f"   地址: {address}")
        print(f"   私钥: {private_key[:20]}...")
        
        return jsonify({
            'success': True,
            'username': username,
            'address': address,
            'private_key': private_key,  # 返回私钥给用户保存
            'message': '注册成功！已自动充值10 ETH，请保存好您的私钥，登录时可以使用用户名或私钥'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/auth/login', methods=['POST'])
def login():
    """用户登录（支持用户名或私钥登录）"""
    try:
        data = request.json
        username_or_key = data.get('username', '').strip() or data.get('private_key', '').strip()
        login_type = data.get('login_type', 'auto')  # 'auto', 'username', 'private_key'
        
        if not username_or_key:
            return jsonify({'error': '用户名或私钥不能为空'}), 400
        
        private_key = None
        
        # 判断是用户名还是私钥
        username = None
        if login_type == 'username':
            # 明确指定使用用户名登录
            if username_or_key in user_accounts:
                private_key = user_accounts[username_or_key]['private_key']
                username = username_or_key
            else:
                return jsonify({'error': '用户名不存在'}), 404
        elif login_type == 'private_key':
            # 明确指定使用私钥登录
            private_key = username_or_key
            if not private_key.startswith('0x'):
                private_key = '0x' + private_key
            
            # 查找对应的用户名（如果有）
            for uname, account_data in user_accounts.items():
                if account_data.get('private_key') == private_key:
                    username = uname
                    break
        else:
            # 自动判断：如果以0x开头且长度>40，认为是私钥；否则尝试用户名
            if username_or_key.startswith('0x') and len(username_or_key) > 40:
                # 看起来是私钥
                private_key = username_or_key
                # 查找对应的用户名
                for uname, account_data in user_accounts.items():
                    if account_data.get('private_key') == private_key:
                        username = uname
                        break
            else:
                # 尝试作为用户名
                if username_or_key in user_accounts:
                    private_key = user_accounts[username_or_key]['private_key']
                    username = username_or_key
                else:
                    # 如果用户名不存在，尝试作为私钥（可能用户输入了不带0x的私钥）
                    private_key = username_or_key
                    if not private_key.startswith('0x'):
                        private_key = '0x' + private_key
        
        # 验证私钥格式
        try:
            account = Account.from_key(private_key)
        except Exception as e:
            return jsonify({'error': f'无效的私钥: {str(e)}'}), 400
        
        # 创建用户会话
        user_id = account.address.lower()
        user_sessions[user_id] = {
            'private_key': private_key,
            'address': account.address,
            'username': username,  # 如果有用户名，存储它
            'login_time': json.dumps(None)  # 简化处理
        }
        save_user_sessions()  # 保存到JSON文件
        
        # 设置session（Flask会自动设置cookie）
        session.permanent = True  # 使session持久化
        session['user_id'] = user_id
        
        # 调试信息
        login_method = f"用户名: {username}" if username else "私钥"
        print(f"\n[SUCCESS] 用户登录成功 ({login_method}): {account.address}")
        print(f"   Session ID: {session.get('user_id')}")
        print(f"   Session keys: {list(session.keys())}")
        
        return jsonify({
            'success': True,
            'user': {
                'address': account.address,
                'username': username,
                'balance': get_balance(account.address)
            }
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/auth/fund', methods=['POST'])
def fund_account():
    """给账户充值ETH（从Anvil默认账户转账）"""
    try:
        data = request.json
        address = data.get('address', '').strip()
        amount_eth = float(data.get('amount', 10))  # 默认10 ETH
        
        if not address:
            return jsonify({'error': '地址不能为空'}), 400
        
        if amount_eth <= 0:
            return jsonify({'error': '充值金额必须大于0'}), 400
        
        w3 = Web3(Web3.HTTPProvider(RPC_URL))
        if not w3.is_connected():
            return jsonify({'error': '无法连接到区块链'}), 500
        
        # 从Anvil默认账户转账
        funder_account = Account.from_key(ANVIL_DEFAULT_ACCOUNT['private_key'])
        amount_wei = Web3.to_wei(amount_eth, 'ether')
        
        # 检查余额
        funder_balance = w3.eth.get_balance(funder_account.address)
        if funder_balance < amount_wei:
            return jsonify({
                'error': f'默认账户余额不足（余额: {Web3.from_wei(funder_balance, "ether")} ETH，需要: {amount_eth} ETH）'
            }), 400
        
        # 构建转账交易
        tx = {
            'from': funder_account.address,
            'to': Web3.to_checksum_address(address),
            'value': amount_wei,
            'gas': 21000,
            'gasPrice': w3.eth.gas_price,
            'nonce': w3.eth.get_transaction_count(funder_account.address)
        }
        
        # 签名并发送交易
        signed_tx = funder_account.sign_transaction(tx)
        tx_hash = w3.eth.send_raw_transaction(signed_tx.rawTransaction)
        receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
        
        if receipt.status == 1:
            new_balance = w3.eth.get_balance(Web3.to_checksum_address(address))
            return jsonify({
                'success': True,
                'tx_hash': tx_hash.hex(),
                'amount_eth': amount_eth,
                'new_balance_eth': str(Web3.from_wei(new_balance, 'ether')),
                'message': f'成功充值 {amount_eth} ETH'
            })
        else:
            return jsonify({'error': '充值交易失败'}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/auth/logout', methods=['POST'])
@require_auth
def logout():
    """用户登出"""
    user_id = session.get('user_id')
    if user_id in user_sessions:
        del user_sessions[user_id]
        save_user_sessions()
        session.clear()
    return jsonify({'success': True})

@app.route('/api/auth/me', methods=['GET'])
@require_auth
def get_current_user():
    """获取当前用户信息"""
    user_id = session.get('user_id')
    user_data = user_sessions[user_id]
    
    return jsonify({
        'address': user_data['address'],
        'username': user_data.get('username'),  # 返回用户名（如果有）
        'balance': get_balance(user_data['address'])
    })

def get_balance(address):
    """获取账户余额"""
    try:
        w3 = Web3(Web3.HTTPProvider(RPC_URL))
        balance = w3.eth.get_balance(address)
        return str(Web3.from_wei(balance, 'ether'))
    except:
        return '0'

@app.route('/api/nodes/register', methods=['POST'])
@require_auth
def register_node():
    """注册为陪审团节点
    
    注意：质押金额由平台统一决定，用户无法自定义。
    当前固定质押金额：0.01 ETH（由 JUROR_STAKE_AMOUNT 配置，与合约中的 JUROR_STAKE 保持一致）
    
    为什么由平台决定？
    1. 统一标准：确保所有陪审团使用相同的质押金额
    2. 防止博弈：避免用户设置过低质押金来降低成为陪审团的门槛
    3. 经济安全：确保陪审团有足够的经济激励认真投票
    """
    try:
        user_id = session.get('user_id')
        client = get_user_client(user_id)

        # 动态计算质押金额
        task_complexity = request.json.get('task_complexity', 1)  # 从请求中获取任务复杂度，默认为1
        base_stake = JUROR_STAKE_AMOUNT  # 基础质押金额（单位：ETH）
        stake_amount = base_stake * task_complexity  # 根据复杂度动态调整质押金额

        stake_wei = Web3.to_wei(stake_amount, 'ether')
        tx_hash = client.register_as_juror(stake_wei)

        return jsonify({
            'success': True,
            'tx_hash': tx_hash,
            'stake_amount': stake_amount,  # 返回实际使用的质押金额
            'message': '节点注册成功'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# 平台统一的质押金额配置（ETH）
TASK_STAKE_AMOUNT = 1  # 任务注册固定质押金额：1 ETH
JUROR_STAKE_AMOUNT = 0.01  # 陪审团注册固定质押金额：0.01 ETH（与合约中的 JUROR_STAKE 保持一致）
CHALLENGER_STAKE_AMOUNT = 0.1  # 挑战者创建挑战固定质押金额：0.1 ETH（与合约中的 CHALLENGER_STAKE 保持一致）

def _simple_content_check(input_text: str) -> dict:
    """
    简单的内容审核规则（降级方案，不依赖AI API）
    
    使用关键词匹配进行基础内容审核
    """
    content_lower = input_text.lower()
    
    # 违规关键词映射
    violation_keywords = {
        '广告': ['免费领取', '点击链接', '加微信', '优惠券', '促销', '打折', 'sale', '广告'],
        '垃圾信息': ['spam', '垃圾', '刷屏', '复制粘贴'],
        '仇恨言论': ['傻逼', 'sb', '脑残', '去死', '歧视', '仇恨'],
        '暴力内容': ['杀', 'kill', '打死', '暴力', '血腥'],
        '成人内容': ['色情', '裸体', 'porn', 'xxx', '成人'],
        '其他违规': ['fuck', 'shit', '操', '妈的', '草']
    }
    
    # 检测违规
    for violation_type, keywords in violation_keywords.items():
        for keyword in keywords:
            if keyword in content_lower:
                return {
                    'is_violation': True,
                    'violation_status': '违规',
                    'violation_type': violation_type,
                    'confidence': 0.7,
                    'explanation': f'内容包含违规关键词，判定为{violation_type}（基于规则检测）',
                    'label': 'NEGATIVE',
                    'score': 0.7,
                    'input': input_text,
                    'model_id': 'rule-based',
                    'model_name': '规则引擎（降级）',
                    'ai_fallback': True
                }
    
    # 未检测到违规
    return {
        'is_violation': False,
        'violation_status': '合规',
        'violation_type': None,
        'confidence': 0.8,
        'explanation': '未检测到违规内容（基于规则检测）',
        'label': 'POSITIVE',
        'score': 0.8,
        'input': input_text,
        'model_id': 'rule-based',
        'model_name': '规则引擎（降级）',
        'ai_fallback': True
    }


def _compute_simple_hash(data: dict) -> bytes:
    """计算简单哈希（不依赖模型）"""
    import hashlib
    hash_string = json.dumps(data, sort_keys=True)
    return hashlib.sha256(hash_string.encode()).digest()


@app.route('/api/tasks/register', methods=['POST'])
@require_auth
def register_task():
    """注册新任务
    
    支持两种模式：
    1. AI自动审核模式 (use_ai=true，默认)
    2. 手动选择模式 (use_ai=false)
    
    流程：
    1. 运行AI分析或使用手动判断结果
    2. 注册任务到链上（质押 1 ETH）
    3. 自动提交判断结果到链上
    
    请求参数：
    - input_text: 要分析的内容（必须）
    - task_type: 任务类型（默认: text-classification）
    - use_ai: 是否使用AI审核（默认: true）
    - judgment: 手动判断结果（use_ai=false时需要）
    - model_ids: 选择的模型ID列表（可选，use_ai=true时）
    - voting_strategy: 投票策略（可选，默认: weighted）
    
    注意：质押金额由平台统一决定，用户无法自定义。
    当前固定质押金额：1 ETH（由 TASK_STAKE_AMOUNT 配置）
    """
    try:
        user_id = session.get('user_id')
        client = get_user_client(user_id)
        
        data = request.json
        input_text = data.get('input_text', '')
        task_type = data.get('task_type', 'text-classification')
           
        if not input_text:
            return jsonify({'error': '输入文本不能为空'}), 400
        
        if len(input_text) < 10:
            return jsonify({'error': '内容长度至少需要10个字符'}), 400

        # 计算文本复杂度
        complexity_score = calculate_info_complexity(input_text)

        # 根据复杂度调整质押金额
        base_stake = TASK_STAKE_AMOUNT  # 基础质押金额（单位：ETH）
        complexity_coefficient = 1 + complexity_score * (3 - 1) # 简单线性映射：复杂度从0到1，系数从1到3

        # 获取用户声誉信息
        user_id = session.get('user_id')
        reputation_score = 0
        if user_id and user_id in user_sessions:
            user_address = user_sessions[user_id].get('address', '')
            if user_address:
                rep_res = settlement_manager.get_reputation(user_address)
                if isinstance(rep_res, dict) and rep_res.get('success'):
                    rep_obj = rep_res.get('reputation', {}) or {}
                    reputation_score = rep_obj.get('score', 0)

        # 声誉系数计算（假设声誉分数在0-1000之间，转换为0.5到1.5的系数）
        reputation_coefficient = 1 - ((reputation_score - 500) / 1000)  # 基于500分为基准
        reputation_coefficient = max(0.5, min(reputation_coefficient, 1.5))  # 限制在0.5到1.5之间

        # 根据复杂度和声誉调整质押金额
        stake_amount = base_stake * complexity_coefficient * reputation_coefficient

        print(f"[DEBUG] 估算质押金额: 基础 {base_stake} ETH, 声誉分数: {reputation_score}, 复杂度系数 {complexity_coefficient}, 声誉系数 {reputation_coefficient} => 质押金额 {stake_amount} ETH")

        # 转换为以太坊单位
        stake_wei = Web3.to_wei(stake_amount, 'ether')

        use_ai = data.get('use_ai', True)  # 默认使用AI
        judgment = data.get('judgment', {})  # 手动判断结果
        model_ids = data.get('model_ids', [])  # 多模型投票
        voting_strategy = data.get('voting_strategy', 'weighted')  # 投票策略
        
        # 步骤1：获取判断结果（AI或手动）
        ai_result = None
        voting_result = None
        analysis_mode = 'ai' if use_ai else 'manual'
        
        if not use_ai:
            # ===== 手动模式 =====
            print(f"[手动审核] 使用手动判断结果")
            violation_status = judgment.get('violation_status', '合规')
            violation_type = judgment.get('violation_type', '')
            is_violation = (violation_status == '违规')
            
            ai_result = {
                'violation_status': violation_status,
                'violation_type': violation_type,
                'is_violation': is_violation,
                'confidence': judgment.get('confidence', 0.9),
                'explanation': judgment.get('explanation', '用户手动判断'),
                'label': 'NEGATIVE' if is_violation else 'POSITIVE',
                'score': judgment.get('confidence', 0.9),
                'analysis_mode': 'manual'
            }
        else:
            # ===== AI模式 =====
            try:
                api_key = os.environ.get('OPENAI_API_KEY')
                
                # 检查是否使用多模型投票
                if model_ids and len(model_ids) > 1:
                    # ===== 多模型投票模式 =====
                    print(f"[多模型投票] 开始分析，模型: {model_ids}, 策略: {voting_strategy}")
                    
                    # 映射投票策略
                    strategy_map = {
                        'majority': VotingStrategy.MAJORITY,
                        'weighted': VotingStrategy.WEIGHTED_AVERAGE,
                        'unanimous': VotingStrategy.UNANIMOUS,
                        'any': VotingStrategy.ANY
                    }
                    strategy = strategy_map.get(voting_strategy, VotingStrategy.WEIGHTED_AVERAGE)
                    
                    # 创建投票器并执行投票
                    voter = create_multi_model_voter(api_key=api_key)
                    voting_result = voter.vote(
                        content=input_text,
                        model_ids=model_ids,
                        task_type=task_type,
                        strategy=strategy
                    )
                    
                    # 将投票结果转换为标准格式
                    ai_result = voting_result.to_dict()
                    ai_result['multi_model'] = True
                    ai_result['model_ids'] = model_ids
                    ai_result['voting_strategy'] = voting_strategy
                    
                    print(f"[多模型投票] 完成: {ai_result.get('violation_status')} "
                          f"(一致性: {ai_result.get('consistency_score', 0):.0%})")
                    
                elif model_ids and len(model_ids) == 1:
                    # ===== 单模型模式（用户指定） =====
                    model_id = model_ids[0]
                    print(f"[AI分析] 使用指定模型 {model_id} 分析...")
                    
                    if model_id == 'rule-based':
                        ai_result = _simple_content_check(input_text)
                    else:
                        runner = AgentRunner(model_id=model_id, api_key=api_key)
                        ai_result = runner.run(input_text, task_type=task_type)
                        
                        if ai_result.get('error'):
                            print(f"[AI分析] 模型返回错误，使用规则引擎降级")
                            ai_error = ai_result.get('error')
                            ai_result = _simple_content_check(input_text)
                            ai_result['ai_error'] = ai_error
                    
                    ai_result['multi_model'] = False
                    ai_result['model_ids'] = model_ids
                    
                else:
                    # ===== 默认单模型模式 =====
                    if api_key and api_key != 'YOUR_OPENAI_API_KEY':
                        try:
                            runner = AgentRunner(api_key=api_key)
                            print(f"[AI分析] 开始分析内容: {input_text[:50]}...")
                            ai_result = runner.run(input_text, task_type=task_type)
                            
                            if ai_result.get('error'):
                                print(f"[AI分析] AI返回错误: {ai_result.get('error')}，使用规则引擎降级")
                                ai_error = ai_result.get('error')
                                ai_result = _simple_content_check(input_text)
                                ai_result['ai_error'] = ai_error
                            else:
                                print(f"[AI分析] 分析完成: {ai_result.get('violation_status')} - {ai_result.get('violation_type')}")
                        except Exception as e:
                            print(f"[AI分析] AI调用异常: {e}，使用规则引擎降级")
                            ai_result = _simple_content_check(input_text)
                            ai_result['ai_error'] = str(e)
                    else:
                        print(f"[AI分析] ⚠️ 未配置有效的OPENAI_API_KEY，使用规则引擎降级")
                        print(f"[AI分析] 提示: 请在 backend/.env 文件中设置 OPENAI_API_KEY")
                        ai_result = _simple_content_check(input_text)
                        ai_result['ai_fallback_reason'] = 'API_KEY_NOT_CONFIGURED'
                    
                    ai_result['multi_model'] = False
                    
            except Exception as e:
                ai_error = str(e)
                print(f"[AI分析] AI分析失败: {ai_error}，使用规则引擎降级")
                ai_result = _simple_content_check(input_text)
                ai_result['ai_error'] = ai_error
                ai_result['multi_model'] = False
        
        # 记录分析模式
        ai_result['analysis_mode'] = analysis_mode
        
        # 步骤2：计算任务哈希并注册到链上
        task_hash = _compute_simple_hash({
            'task_type': task_type,
            'input': input_text
        })
        
        # 注册任务（使用动态计算的质押金额）
        task_id = client.register_task(task_hash, stake_wei)
        
        # 存储任务的原始输入文本到JSON文件
        task_inputs[task_id] = input_text
        save_task_inputs()
        print(f"[DEBUG] 任务 #{task_id} 的输入文本已保存: {input_text[:50]}...")
        print(f"[DEBUG] 当前 task_inputs 中有 {len(task_inputs)} 个任务: {list(task_inputs.keys())}")
        
        # 步骤3：自动提交AI判断结果到链上
        result_hash = _compute_simple_hash({
            "label": ai_result.get("label", ""),
            "score": round(ai_result.get("score", 0), 4),
            "input": input_text,
            "violation_type": ai_result.get("violation_type", "")
        })
        
        try:
            tx_hash = client.submit_result(task_id, result_hash)
            print(f"[AI分析] 结果已提交到链上: {tx_hash}")
            
            # 保存AI判断结果到本地数据
            submitter_address = client.account.address.lower()
            if task_id not in task_results:
                task_results[task_id] = {}
            task_results[task_id][submitter_address] = ai_result
            save_json_file(TASK_RESULTS_FILE, task_results)
            
            mode_text = '手动判断' if analysis_mode == 'manual' else 'AI判断'
            return jsonify({
                'success': True,
                'task_id': task_id,
                'task_hash': task_hash.hex(),
                'stake_amount': stake_amount,
                'ai_result': ai_result,
                'result': ai_result,
                'analysis_mode': analysis_mode,
                'result_submitted': True,
                'message': f'留言发布成功！{mode_text}: {ai_result.get("violation_status")}'
            })
        except Exception as submit_error:
            print(f"[AI分析] 提交结果失败: {submit_error}")
            # 任务已注册，但结果提交失败，返回部分成功
            return jsonify({
                'success': True,
                'task_id': task_id,
                'task_hash': task_hash.hex(),
                'stake_amount': stake_amount,
                'ai_result': ai_result,
                'result_submitted': False,
                'submit_error': str(submit_error),
                'message': '任务注册成功，但AI结果提交失败，请稍后手动提交'
        })
    except Exception as e:
        import traceback
        print(f"[ERROR] 任务注册失败: {e}")
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@app.route('/api/tasks/estimate-stake', methods=['POST'])
@require_auth
def estimate_stake():
    """估算任务注册时的质押金额（基于文本复杂度与用户声誉），用于前端展示准确数值"""
    try:
        data = request.get_json() or {}
        input_text = data.get('input_text', '')
        if not isinstance(input_text, str) or not input_text.strip():
            return jsonify({'success': False, 'error': 'input_text 不能为空'}), 400

        # 计算文本复杂度
        complexity_score = calculate_info_complexity(input_text)
        base_stake = TASK_STAKE_AMOUNT
        complexity_coefficient = complexity_score

        # 获取当前用户地址并尝试通过结算管理器读取声誉，失败时回退到文件
        user_id = session.get('user_id')
        reputation_score = 0
        if user_id and user_id in user_sessions:
            user_address = user_sessions[user_id].get('address', '')
            if user_address:
                try:
                    rep_res = settlement_manager.get_reputation(user_address)
                    if isinstance(rep_res, dict) and rep_res.get('success'):
                        rep_obj = rep_res.get('reputation', {}) or {}
                        reputation_score = rep_obj.get('score', 0)
                    else:
                        reputation_data = load_json_file(DATA_DIR / 'reputations.json', {})
                        user_reputation = reputation_data.get(user_address) or reputation_data.get(user_address.lower(), {}) or {}
                        reputation_score = user_reputation.get('score', 0)
                except Exception:
                    reputation_data = load_json_file(DATA_DIR / 'reputations.json', {})
                    user_reputation = reputation_data.get(user_address) or reputation_data.get(user_address.lower(), {}) or {}
                    reputation_score = user_reputation.get('score', 0)

        # 声誉系数计算（与 register_task 保持一致）
        reputation_coefficient = 1 + ((reputation_score - 500) / 1000)
        reputation_coefficient = max(0.5, min(reputation_coefficient, 1.5))

        stake_amount = base_stake * (1 + complexity_coefficient) * reputation_coefficient

        print(f"[DEBUG] 估算质押金额: 基础 {base_stake} ETH, 声誉分数: {reputation_score}, 复杂度系数 {complexity_coefficient}, 声誉系数 {reputation_coefficient} => 质押金额 {stake_amount} ETH")

        # 计算优先级（与 register_task 保持一致）
        priority = 'low'
        if reputation_score > 700:
            priority = 'high'
        elif reputation_score > 400:
            priority = 'medium'

        return jsonify({
            'success': True,
            'stake_amount': stake_amount,
            'priority': priority,
            'reputation_score': reputation_score,
            'complexity': complexity_score
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tasks/<int:task_id>/input', methods=['GET'])
def get_task_input(task_id):
    """获取任务的原始输入文本"""
    try:
        if task_id in task_inputs:
            return jsonify({
                'success': True,
                'input_text': task_inputs[task_id]
            })
        else:
            return jsonify({
                'success': False,
                'error': f'任务 #{task_id} 的输入文本未找到。该任务可能是通过其他方式（如demo.py）注册的，请通过前端重新注册任务以确保输入文本被正确存储。'
            }), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ai/analyze', methods=['POST'])
def analyze_content():
    """已废弃：不再使用AI自动分析，改为手动选择

    注意：此端点已废弃，返回空结果提示用户手动选择
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'error': '请求数据为空'}), 400

        content = data.get('content', '').strip()
        task_type = data.get('task_type', 'text-classification')

        if not content:
            return jsonify({'success': False, 'error': '内容不能为空'}), 400

        if len(content) < 10:
            return jsonify({'success': False, 'error': '内容长度至少需要10个字符'}), 400

        if len(content) > 500:
            return jsonify({'success': False, 'error': '内容长度不能超过500个字符'}), 400

        # 不再使用AI自动分析，返回空结果提示用户手动选择
        return jsonify({
            'success': True,
            'input_text': content,
            'result': {
                'label': None,
                'score': None,
                'violation_status': None,
                'is_violation': None,
                'confidence': None,
                'violation_type': None,
                'manual_required': True  # 标记需要手动选择
            },
            'message': '请手动选择违规状态'
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tasks/<int:task_id>/run-ai', methods=['POST'])
def run_ai_task(task_id):
    """已废弃：不再使用AI自动分析，改为手动选择

    注意：此端点已废弃，返回空结果提示用户手动选择
    """
    try:
        # 获取任务的原始输入文本
        if task_id not in task_inputs:
            return jsonify({
                'success': False,
                'error': f'任务 #{task_id} 的输入文本未找到。该任务可能是通过其他方式（如demo.py）注册的，请通过前端重新注册任务以确保输入文本被正确存储。'
            }), 404

        input_text = task_inputs[task_id]

        # 不再使用AI自动分析，返回空结果提示用户手动选择
        return jsonify({
            'success': True,
            'input_text': input_text,
            'result': {
                'label': None,
                'score': None,
                'violation_status': None,
                'is_violation': None,
                'confidence': None,
                'manual_required': True  # 标记需要手动选择
            },
            'message': '请手动选择违规状态'
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tasks/<int:task_id>/submit', methods=['POST'])
@require_auth
def submit_result(task_id):
    """提交任务结果

    支持两种模式：
    1. AI分析模式 (use_ai=true) - 调用真正的AI分析内容
    2. 手动选择模式 (use_ai=false) - 使用前端用户的判断结果
    
    请求参数:
    {
        "use_ai": true/false,  // 是否使用AI分析（默认false）
        "model_id": "gpt-4o-mini",  // AI模型ID（use_ai=true时可选）
        "judgment": {  // use_ai=false时必须提供
            "violation_status": "合规/违规",
            "violation_type": "广告/仇恨言论/...",
            "confidence": 0.9,
            "explanation": "判断理由"
        }
    }
    """
    try:
        user_id = session.get('user_id')
        client = get_user_client(user_id)

        data = request.get_json() if request.is_json else {}
        use_ai = data.get('use_ai', False)
        model_id = data.get('model_id', 'gpt-4o-mini')
        
        # 获取任务的原始输入文本
        if task_id not in task_inputs:
            return jsonify({'error': '任务输入文本未找到，无法进行AI分析'}), 404
        input_text = task_inputs[task_id]
        
        if use_ai:
            # ===== AI分析模式 =====
            try:
                runner = AgentRunner(model_id=model_id)
                ai_result = runner.run(input_text)
                
                result = {
                    'violation_status': ai_result.get('violation_status', '合规'),
                    'violation_type': ai_result.get('violation_type', ''),
                    'judge_address': client.account.address,
                    'confidence': ai_result.get('confidence', 0.9),
                    'explanation': ai_result.get('explanation', 'AI分析'),
                    'is_violation': ai_result.get('is_violation', False),
                    'label': ai_result.get('label', 'POSITIVE'),
                    'score': ai_result.get('score', 0.9),
                    'model_id': model_id,
                    'analysis_mode': 'ai'
                }
                mode_message = f'AI分析结果（{model_id}）'
            except Exception as e:
                return jsonify({'error': f'AI分析失败: {str(e)}'}), 500
        else:
            # ===== 手动选择模式 =====
            judgment = data.get('judgment', {})
            violation_status = judgment.get('violation_status', '合规')
            violation_type = judgment.get('violation_type', '')
            confidence = judgment.get('confidence', 0.9)
            explanation = judgment.get('explanation', '用户手动判断')
            
            is_violation = (violation_status == '违规')
            result = {
                'violation_status': violation_status,
                'violation_type': violation_type,
                'judge_address': client.account.address,
                'confidence': confidence,
                'explanation': explanation,
                'is_violation': is_violation,
                'label': 'NEGATIVE' if is_violation else 'POSITIVE',
                'score': confidence,
                'analysis_mode': 'manual'
            }
            mode_message = '用户手动判断'

        # 计算结果哈希（手动模式使用hash_only，避免初始化AI）
        if not use_ai:
            runner = AgentRunner(hash_only=True)
        result_hash = runner.compute_result_hash(result)

        # 提交结果到区块链
        tx_hash = client.submit_result(task_id, result_hash)

        # 保存判断结果到本地数据
        submitter_address = client.account.address.lower()
        if task_id not in task_results:
            task_results[task_id] = {}
        task_results[task_id][submitter_address] = result

        save_json_file(TASK_RESULTS_FILE, task_results)

        return jsonify({
            'success': True,
            'tx_hash': tx_hash,
            'result': result,
            'result_hash': result_hash.hex(),
            'analysis_mode': 'ai' if use_ai else 'manual',
            'message': f'{mode_message}：{result["violation_status"]}'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/challenges/create', methods=['POST'])
@require_auth
def create_challenge():
    """创建挑战
    
    注意：质押金额根据用户的信誉动态计算，用户无法自定义。
    动态质押金额：基于用户信誉系数计算，范围在0.05 ETH到0.15 ETH之间
    支持两种模式：
    1. AI分析模式 (use_ai=true) - 调用真正的AI分析内容
    2. 手动选择模式 (use_ai=false) - 使用前端用户的判断结果
    
    请求参数:
    {
        "task_id": 1,
        "use_ai": true/false,  // 是否使用AI分析（默认false）
        "model_id": "gpt-4o-mini",  // AI模型ID（use_ai=true时可选）
        "judgment": {  // use_ai=false时必须提供
            "violation_status": "合规/违规",
            "violation_type": "广告/仇恨言论/...",
            "confidence": 0.9,
            "explanation": "判断理由"
        }
    }
    
    注意：质押金额由平台统一决定（0.1 ETH）
    """
    try:
        user_id = session.get('user_id')
        client = get_user_client(user_id)
        
        data = request.json
        task_id = data.get('task_id')
        use_ai = data.get('use_ai', False)
        model_id = data.get('model_id', 'gpt-4o-mini')
        
        if task_id is None:
            return jsonify({'error': '任务ID不能为空'}), 400
        
        # 获取任务的原始输入文本
        if task_id not in task_inputs:
            return jsonify({'error': '任务输入文本未找到'}), 404
        
        input_text = task_inputs[task_id]
        
        if use_ai:
            # ===== AI分析模式 =====
            try:
                runner = AgentRunner(model_id=model_id)
                ai_result = runner.run(input_text)
                
                result = {
                    'violation_status': ai_result.get('violation_status', '合规'),
                    'violation_type': ai_result.get('violation_type', ''),
                    'judge_address': client.account.address,
                    'confidence': ai_result.get('confidence', 0.9),
                    'explanation': ai_result.get('explanation', 'AI分析'),
                    'is_violation': ai_result.get('is_violation', False),
                    'label': ai_result.get('label', 'POSITIVE'),
                    'score': ai_result.get('score', 0.9),
                    'input': input_text,
                    'model_id': model_id,
                    'analysis_mode': 'ai'
                }
                mode_message = f'AI分析创建挑战（{model_id}）'
            except Exception as e:
                return jsonify({'error': f'AI分析失败: {str(e)}'}), 500
        else:
            # ===== 手动选择模式 =====
            judgment = data.get('judgment', {})
            violation_status = judgment.get('violation_status', '合规')
            violation_type = judgment.get('violation_type', '')
            confidence = judgment.get('confidence', 0.9)
            explanation = judgment.get('explanation', '用户手动判断')
            
            is_violation = (violation_status == '违规')
            result = {
                'violation_status': violation_status,
                'violation_type': violation_type,
                'judge_address': client.account.address,
                'confidence': confidence,
                'explanation': explanation,
                'is_violation': is_violation,
                'label': 'NEGATIVE' if is_violation else 'POSITIVE',
                'score': confidence,
                'input': input_text,
                'analysis_mode': 'manual'
            }
            mode_message = '用户手动判断创建挑战'
        
        # 计算结果哈希（手动模式使用hash_only，避免初始化AI）
        if not use_ai:
            runner = AgentRunner(hash_only=True)
        correct_result_hash = runner.compute_result_hash(result)
        
        # 根据用户信誉调整挑战者质押金额（基于 CHALLENGER_STAKE_AMOUNT）
        # 优先通过后端 /api/reputation 接口获取声誉，如不可用则回退到 settlement_manager，再回退到本地文件
        user_data = user_sessions.get(user_id, {})
        user_address = user_data.get('address', '')
        reputation_score = 0

        if user_address:
            try:
                # 调用本服务对外的声誉接口（短超时，避免阻塞）
                api_url = f'http://localhost:5000/api/reputation/{user_address}'
                resp = requests.get(api_url, timeout=2)
                if resp.status_code == 200:
                    j = resp.json()
                    if j.get('success'):
                        rep_obj = j.get('reputation') or {}
                        reputation_score = rep_obj.get('score', 0)
                    else:
                        # 如果API返回非success，尝试直接使用settlement_manager作为后备
                        rep_res = settlement_manager.get_reputation(user_address)
                        if isinstance(rep_res, dict) and rep_res.get('success'):
                            reputation_score = (rep_res.get('reputation') or {}).get('score', 0)
                        else:
                            # 最后回退到本地文件
                            reputation_data = load_json_file(DATA_DIR / 'reputations.json', {})
                            user_reputation = reputation_data.get(user_address) or reputation_data.get(user_address.lower(), {}) or {}
                            reputation_score = user_reputation.get('score', 0)
                else:
                    # 非200响应，尝试直接从结算管理器获取
                    rep_res = settlement_manager.get_reputation(user_address)
                    if isinstance(rep_res, dict) and rep_res.get('success'):
                        reputation_score = (rep_res.get('reputation') or {}).get('score', 0)
                    else:
                        reputation_data = load_json_file(DATA_DIR / 'reputations.json', {})
                        user_reputation = reputation_data.get(user_address) or reputation_data.get(user_address.lower(), {}) or {}
                        reputation_score = user_reputation.get('score', 0)
            except Exception:
                # 出现异常时回退到本地文件
                reputation_data = load_json_file(DATA_DIR / 'reputations.json', {})
                user_reputation = reputation_data.get(user_address) or reputation_data.get(user_address.lower(), {}) or {}

        # 计算信誉系数：以500为基准，设计为信誉越高，系数越小（即挑战者押金越低）
        # 公式：coeff = 1 - (score-500)/500 -> score=500 ->1, score=1000 ->0 -> 限制为0.5最低
        reputation_coefficient = 1 - ((reputation_score - 500) / 500)
        reputation_coefficient = max(0.5, min(reputation_coefficient, 2.0))

        stake_amount = CHALLENGER_STAKE_AMOUNT * reputation_coefficient

        print(f"   [DEBUG] 用户声誉分数: {reputation_score}, 信誉系数: {reputation_coefficient}, 最终挑战者质押金额: {stake_amount} ETH")
        # 创建挑战（需要质押）
        challenge_id = client.challenge_result(task_id, correct_result_hash, stake_amount)
        
        return jsonify({
            'success': True,
            'challenge_id': challenge_id,
            'stake_amount': stake_amount,
            'result': {
                'violation_status': result['violation_status'],
                'is_violation': result['is_violation'],
                'label': result['label'],
                'explanation': result['explanation']
            },
            'analysis_mode': 'ai' if use_ai else 'manual',
            'message': mode_message
        })
    except Exception as e:
        error_msg = str(e)
        if "Task not in Executed status" in error_msg:
            detailed_error = "任务状态不正确，可能已经被挑战或结算"
        elif "Task not in Challenged status" in error_msg:
            detailed_error = "任务状态不是Challenged，无法转移资金"
        elif "Challenger stake out of valid range" in error_msg:
            detailed_error = "挑战者质押金额超出有效范围（0.05 ETH - 0.15 ETH）"
        elif "Not enough jurors" in error_msg:
            detailed_error = "可用的陪审团数量不足（需要排除挑战者和提交者）"
        elif "execution reverted" in error_msg.lower():
            detailed_error = f"智能合约执行失败并回滚: {error_msg}"
        else:
            detailed_error = f"创建挑战时发生未知错误: {error_msg}"
        
        return jsonify({'error': detailed_error}), 500

@app.route('/api/challenges/<int:challenge_id>/vote', methods=['POST'])
@require_auth
def vote_on_challenge(challenge_id):
    """陪审团对挑战投票
    
    支持两种模式：
    1. AI分析模式 (use_ai=true) - 调用真正的AI分析内容
    2. 手动选择模式 (use_ai=false) - 使用前端用户的判断结果
    
    请求参数:
    {
        "task_id": 1,
        "use_ai": true/false,  // 是否使用AI分析（默认false）
        "model_id": "gpt-4o-mini",  // AI模型ID（use_ai=true时可选）
        "judgment": {  // use_ai=false时必须提供
            "violation_status": "合规/违规",
            "violation_type": "广告/仇恨言论/...",
            "confidence": 0.9,
            "explanation": "判断理由"
        }
    }
    """
    try:
        user_id = session.get('user_id')
        client = get_user_client(user_id)
        
        data = request.json
        task_id = data.get('task_id')
        use_ai = data.get('use_ai', False)
        model_id = data.get('model_id', 'gpt-4o-mini')
        
        if task_id is None:
            return jsonify({'error': '任务ID不能为空'}), 400
        
        # 获取任务的原始输入文本
        if task_id not in task_inputs:
            return jsonify({'error': '任务输入文本未找到'}), 404
        
        input_text = task_inputs[task_id]
        
        if use_ai:
            # ===== AI分析模式 =====
            try:
                runner = AgentRunner(model_id=model_id)
                ai_result = runner.run(input_text)
                
                result = {
                    'violation_status': ai_result.get('violation_status', '合规'),
                    'violation_type': ai_result.get('violation_type', ''),
                    'judge_address': client.account.address,
                    'confidence': ai_result.get('confidence', 0.9),
                    'explanation': ai_result.get('explanation', 'AI分析'),
                    'is_violation': ai_result.get('is_violation', False),
                    'label': ai_result.get('label', 'POSITIVE'),
                    'score': ai_result.get('score', 0.9),
                    'input': input_text,
                    'model_id': model_id,
                    'analysis_mode': 'ai'
                }
                mode_message = f'AI分析投票（{model_id}）'
            except Exception as e:
                return jsonify({'error': f'AI分析失败: {str(e)}'}), 500
        else:
            # ===== 手动选择模式 =====
            judgment = data.get('judgment', {})
            violation_status = judgment.get('violation_status', '合规')
            violation_type = judgment.get('violation_type', '')
            confidence = judgment.get('confidence', 0.9)
            explanation = judgment.get('explanation', '用户手动判断')
            
            is_violation = (violation_status == '违规')
            result = {
                'violation_status': violation_status,
                'violation_type': violation_type,
                'judge_address': client.account.address,
                'confidence': confidence,
                'explanation': explanation,
                'is_violation': is_violation,
                'label': 'NEGATIVE' if is_violation else 'POSITIVE',
                'score': confidence,
                'input': input_text,
                'analysis_mode': 'manual'
            }
            runner = AgentRunner(hash_only=True)
            mode_message = '用户手动判断投票'
        
        # 创建挑战处理器并投票
        handler = ChallengeHandler(client, runner)
        tx_hash = handler.vote_as_juror(challenge_id, task_id, input_text, manual_result=result)
        
        # 记录陪审员投票信息
        vote_hash = runner.compute_result_hash(result)
        settlement_manager.record_juror_vote(challenge_id, client.account.address, vote_hash)
        
        return jsonify({
            'success': True,
            'tx_hash': tx_hash,
            'result': {
                'violation_status': result['violation_status'],
                'is_violation': result['is_violation'],
                'label': result['label'],
                'explanation': result['explanation']
            },
            'analysis_mode': 'ai' if use_ai else 'manual',
            'message': mode_message
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    """获取所有任务"""
    try:
        print(f"[DEBUG] 获取任务列表...")
        print(f"[DEBUG] 当前 task_inputs 中有 {len(task_inputs)} 个任务: {list(task_inputs.keys())}")
        
        # 创建一个临时客户端来获取ABI（不需要私钥）
        temp_client = VACPClient(RPC_URL, REGISTRY_ADDRESS, JUDGE_ADDRESS, None)
        w3 = Web3(Web3.HTTPProvider(RPC_URL))
        
        # 检查合约是否已部署
        code = w3.eth.get_code(Web3.to_checksum_address(REGISTRY_ADDRESS))
        if code == b'':
            return jsonify({
                'success': True,
                'tasks': [],
                'message': '合约未部署，请先部署智能合约'
            })
        
        registry = w3.eth.contract(
            address=Web3.to_checksum_address(REGISTRY_ADDRESS),
            abi=temp_client._load_registry_abi()
        )
        
        task_count = registry.functions.taskCount().call()
        print(f"[DEBUG] 链上任务总数: {task_count}")
        tasks = []
        
        for i in range(task_count):
            try:
                task = registry.functions.getTask(i).call()
                task_data = {
                    'id': i,
                    'taskHash': task[0].hex(),
                    'submitter': task[1],
                    'stakeAmount': str(Web3.from_wei(task[2], 'ether')),
                    'status': task[3],
                    'createdAt': task[4],
                    'resultHash': task[5].hex() if task[5] != b'\x00' * 32 else None,
                    'resultSubmitter': task[6],
                    'resultSubmittedAt': task[7] if len(task) > 7 else 0
                }
                # 添加原始输入文本（如果存在）
                has_input = i in task_inputs
                print(f"[DEBUG] 任务 #{i}: submitter={task[1][:10]}..., status={task[3]}, has_input={has_input}")
                if has_input:
                    task_data['inputText'] = task_inputs[i]
                
                # 添加已提交的审核结果（如果存在）
                if i in task_results and task_data.get('resultSubmitter'):
                    result_submitter = task_data['resultSubmitter'].lower()
                    # 尝试匹配小写地址
                    if result_submitter in task_results[i]:
                        task_data['submittedResult'] = task_results[i][result_submitter]
                    else:
                        # 如果小写不匹配，尝试匹配原始地址（兼容旧数据）
                        original_submitter = task_data['resultSubmitter']
                        if original_submitter in task_results[i]:
                            task_data['submittedResult'] = task_results[i][original_submitter]
                        else:
                            # 如果都不匹配，尝试查找任何提交者的结果（兼容性处理）
                            if task_results[i]:
                                # 取第一个结果（通常只有一个提交者）
                                first_key = list(task_results[i].keys())[0]
                                task_data['submittedResult'] = task_results[i][first_key]
                
                # 检查任务是否已被删除
                if i in deleted_tasks:
                    # 跳过已删除的任务，不返回给前端
                    print(f"[DEBUG] 任务 #{i} 已被删除，跳过")
                    continue
                else:
                    task_data['deleted'] = False
                
                # 只添加有输入文本的任务（确保前端能正常显示内容）
                # 如果没有输入文本，可能是通过其他方式创建的任务，前端无法显示
                if i in task_inputs:
                    tasks.append(task_data)
                else:
                    print(f"[WARNING] 任务 #{i} 没有输入文本（可能通过其他方式创建），跳过显示")
            except:
                continue
        
        return jsonify({'success': True, 'tasks': tasks})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/challenges', methods=['GET'])
def get_challenges():
    """获取所有挑战"""
    try:
        # 创建一个临时客户端来获取ABI（不需要私钥）
        temp_client = VACPClient(RPC_URL, REGISTRY_ADDRESS, JUDGE_ADDRESS, None)
        w3 = Web3(Web3.HTTPProvider(RPC_URL))
        
        # 检查合约是否已部署
        code = w3.eth.get_code(Web3.to_checksum_address(JUDGE_ADDRESS))
        if code == b'':
            return jsonify({
                'success': True,
                'challenges': [],
                'message': '合约未部署，请先部署智能合约'
            })
        
        judge = w3.eth.contract(
            address=Web3.to_checksum_address(JUDGE_ADDRESS),
            abi=temp_client._load_judge_abi()
        )
        
        challenge_count = judge.functions.challengeCount().call()
        challenges = []
        
        for i in range(challenge_count):
            try:
                challenge = judge.functions.getChallenge(i).call()
                # 获取该挑战的陪审团列表
                jurors = []
                try:
                    jurors = judge.functions.getChallengeJurors(i).call()
                    # 确保jurors是列表格式
                    if not isinstance(jurors, list):
                        jurors = list(jurors) if jurors else []
                except Exception as juror_error:
                    # 如果获取陪审团失败，记录错误但继续处理
                    print(f"[WARNING] 获取挑战 #{i} 的陪审团失败: {juror_error}")
                    jurors = []
                
                challenges.append({
                    'id': i,
                    'taskId': challenge[0],
                    'challenger': challenge[1],
                    'resultSubmitter': challenge[2],
                    'status': challenge[3],
                    'votesForChallenger': challenge[4],
                    'votesForSubmitter': challenge[5],
                    'jurors': jurors  # 添加陪审团列表（即使为空也添加）
                })
            except Exception as e:
                print(f"[ERROR] 处理挑战 #{i} 时出错: {e}")
                continue
        
        return jsonify({'success': True, 'challenges': challenges})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/jurors/pool', methods=['GET'])
def get_juror_pool():
    """获取整个陪审团池（所有已注册的陪审团）"""
    try:
        # 创建一个临时客户端来获取ABI（不需要私钥）
        temp_client = VACPClient(RPC_URL, REGISTRY_ADDRESS, JUDGE_ADDRESS, None)
        w3 = Web3(Web3.HTTPProvider(RPC_URL))
        
        # 检查合约是否已部署
        code = w3.eth.get_code(Web3.to_checksum_address(JUDGE_ADDRESS))
        if code == b'':
            return jsonify({
                'success': True,
                'jurors': [],
                'message': '合约未部署，请先部署智能合约'
            })
        
        judge = w3.eth.contract(
            address=Web3.to_checksum_address(JUDGE_ADDRESS),
            abi=temp_client._load_judge_abi()
        )
        
        # 获取所有陪审团地址（遍历jurorPool数组）
        jurors = []
        i = 0
        while i < 100:  # 最多检查100个陪审团
            try:
                juror = judge.functions.jurorPool(i).call()
                # 如果遇到零地址，说明已经遍历完所有元素
                if juror == "0x0000000000000000000000000000000000000000":
                    break
                jurors.append(juror)
                i += 1
            except:
                # 如果访问失败，说明已经遍历完所有元素
                break
        
        return jsonify({
            'success': True,
            'jurors': jurors,
            'count': len(jurors)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/challenges/<int:challenge_id>/jurors', methods=['GET'])
def get_challenge_jurors(challenge_id):
    """获取挑战的陪审团列表及投票状态"""
    try:
        # 创建一个临时客户端来获取ABI（不需要私钥）
        temp_client = VACPClient(RPC_URL, REGISTRY_ADDRESS, JUDGE_ADDRESS, None)
        w3 = Web3(Web3.HTTPProvider(RPC_URL))
        judge = w3.eth.contract(
            address=Web3.to_checksum_address(JUDGE_ADDRESS),
            abi=temp_client._load_judge_abi()
        )
        
        # 获取挑战信息
        challenge_info = judge.functions.getChallenge(challenge_id).call()
        challenger = challenge_info[1]  # challenger is at index 1
        
        jurors = judge.functions.getChallengeJurors(challenge_id).call()
        
        # 检查每个陪审团的投票状态和是否是挑战者
        jurors_with_status = []
        for juror in jurors:
            is_challenger = juror.lower() == challenger.lower()
            jurors_with_status.append({
                'address': juror,
                'is_challenger': is_challenger,
                'has_voted': None  # 无法直接查询，需要通过其他方式
            })
        
        return jsonify({
            'success': True,
            'challenger': challenger,
            'jurors': jurors,
            'jurors_with_status': jurors_with_status,
            'note': '如果is_challenger为true，说明该陪审团也是挑战者'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/challenges/<int:challenge_id>/check-vote/<address>', methods=['GET'])
def check_juror_vote(challenge_id, address):
    """检查特定地址是否已经投票（通过尝试模拟投票来检测）"""
    try:
        temp_client = VACPClient(RPC_URL, REGISTRY_ADDRESS, JUDGE_ADDRESS, None)
        w3 = Web3(Web3.HTTPProvider(RPC_URL))
        judge = w3.eth.contract(
            address=Web3.to_checksum_address(JUDGE_ADDRESS),
            abi=temp_client._load_judge_abi()
        )
        
        # 获取挑战信息
        challenge_info = judge.functions.getChallenge(challenge_id).call()
        jurors = judge.functions.getChallengeJurors(challenge_id).call()
        
        # 检查地址是否是陪审团
        address_checksum = Web3.to_checksum_address(address)
        is_juror = address_checksum.lower() in [j.lower() for j in jurors]
        
        if not is_juror:
            return jsonify({
                'success': True,
                'is_juror': False,
                'has_voted': False,
                'message': '该地址不是该挑战的选中陪审团'
            })
        
        # 尝试模拟投票来检查是否已投票
        # 使用一个假的vote_hash来测试
        test_vote_hash = b'\x00' * 32
        try:
            # 尝试call来模拟投票
            judge.functions.submitJurorVote(challenge_id, test_vote_hash).call({'from': address_checksum})
            # 如果call成功，说明还没有投票
            has_voted = False
        except Exception as e:
            error_str = str(e)
            if "Already voted" in error_str:
                has_voted = True
            else:
                # 其他错误，无法确定
                has_voted = None
        
        return jsonify({
            'success': True,
            'is_juror': True,
            'has_voted': has_voted,
            'address': address_checksum
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/challenges/my-juror-duties', methods=['GET'])
@require_auth
def get_my_juror_duties():
    """获取当前用户被选为陪审团的挑战列表"""
    try:
        user_id = session.get('user_id')
        user_data = user_sessions[user_id]
        user_address = user_data['address']
        
        # 创建一个临时客户端来获取ABI（不需要私钥）
        temp_client = VACPClient(RPC_URL, REGISTRY_ADDRESS, JUDGE_ADDRESS, None)
        w3 = Web3(Web3.HTTPProvider(RPC_URL))
        judge = w3.eth.contract(
            address=Web3.to_checksum_address(JUDGE_ADDRESS),
            abi=temp_client._load_judge_abi()
        )
        
        challenge_count = judge.functions.challengeCount().call()
        my_challenges = []
        
        for i in range(challenge_count):
            try:
                challenge = judge.functions.getChallenge(i).call()
                # 获取该挑战的陪审团列表
                jurors = judge.functions.getChallengeJurors(i).call()
                
                # 检查当前用户是否在陪审团列表中
                if user_address.lower() in [j.lower() for j in jurors]:
                    # 检查挑战状态：0=Pending, 1=Voting, 2=Settled
                    challenge_status = challenge[3]
                    # 只返回状态为Voting（1）的挑战，已结算的（2）不显示
                    if challenge_status == 1:  # Voting status - 可以投票
                        my_challenges.append({
                            'id': i,
                            'taskId': challenge[0],
                            'challenger': challenge[1],
                            'resultSubmitter': challenge[2],
                            'status': challenge_status,
                            'votesForChallenger': challenge[4],
                            'votesForSubmitter': challenge[5],
                            'jurors': jurors
                        })
                    # 如果状态是Settled（2），说明已经结算，不显示在待投票列表中
            except Exception as e:
                continue
        
        return jsonify({'success': True, 'challenges': my_challenges})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/tasks/submittable', methods=['GET'])
def get_submittable_tasks():
    """获取可以提交结果的任务列表（状态为Registered）"""
    try:
        temp_client = VACPClient(RPC_URL, REGISTRY_ADDRESS, JUDGE_ADDRESS, None)
        w3 = Web3(Web3.HTTPProvider(RPC_URL))
        registry = w3.eth.contract(
            address=Web3.to_checksum_address(REGISTRY_ADDRESS),
            abi=temp_client._load_registry_abi()
        )
        
        task_count = registry.functions.taskCount().call()
        tasks = []
        
        for i in range(task_count):
            try:
                task = registry.functions.getTask(i).call()
                # 只返回状态为Registered（0）的任务
                if task[3] == 0:  # Registered status
                    task_data = {
                        'id': i,
                        'taskHash': task[0].hex(),
                        'submitter': task[1],
                        'stakeAmount': str(Web3.from_wei(task[2], 'ether')),
                        'status': task[3],
                        'createdAt': task[4]
                    }
                    # 添加原始输入文本（如果存在）
                    if i in task_inputs:
                        task_data['inputText'] = task_inputs[i]
                    
                    # 添加已提交的审核结果（如果存在）
                    if i in task_results and task_data.get('resultSubmitter'):
                        result_submitter = task_data['resultSubmitter'].lower()
                        if result_submitter in task_results[i]:
                            task_data['submittedResult'] = task_results[i][result_submitter]
                        else:
                            original_submitter = task_data['resultSubmitter']
                            if original_submitter in task_results[i]:
                                task_data['submittedResult'] = task_results[i][original_submitter]
                            elif task_results[i]:
                                first_key = list(task_results[i].keys())[0]
                                task_data['submittedResult'] = task_results[i][first_key]
                    
                    # 过滤已删除的任务
                    if i not in deleted_tasks:
                        tasks.append(task_data)
            except:
                continue
        
        return jsonify({'success': True, 'tasks': tasks})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/tasks/challengeable', methods=['GET'])
def get_challengeable_tasks():
    """获取可以挑战的任务列表（状态为Executed）"""
    try:
        temp_client = VACPClient(RPC_URL, REGISTRY_ADDRESS, JUDGE_ADDRESS, None)
        w3 = Web3(Web3.HTTPProvider(RPC_URL))
        
        # 检查合约是否已部署
        code = w3.eth.get_code(Web3.to_checksum_address(REGISTRY_ADDRESS))
        if code == b'':
            return jsonify({
                'success': True,
                'tasks': [],
                'message': '合约未部署，请先部署智能合约'
            })
        
        registry = w3.eth.contract(
            address=Web3.to_checksum_address(REGISTRY_ADDRESS),
            abi=temp_client._load_registry_abi()
        )
        
        task_count = registry.functions.taskCount().call()
        tasks = []
        
        for i in range(task_count):
            try:
                task = registry.functions.getTask(i).call()
                # 只返回状态为Executed（1）的任务
                if task[3] == 1:  # Executed status
                    task_data = {
                        'id': i,
                        'taskHash': task[0].hex(),
                        'submitter': task[1],
                        'stakeAmount': str(Web3.from_wei(task[2], 'ether')),
                        'status': task[3],
                        'createdAt': task[4],
                        'resultHash': task[5].hex() if task[5] != b'\x00' * 32 else None,
                        'resultSubmitter': task[6]
                    }
                    # 添加原始输入文本（如果存在）
                    if i in task_inputs:
                        task_data['inputText'] = task_inputs[i]
                    
                    # 添加已提交的审核结果（如果存在）
                    if i in task_results and task_data.get('resultSubmitter'):
                        result_submitter = task_data['resultSubmitter'].lower()
                        if result_submitter in task_results[i]:
                            task_data['submittedResult'] = task_results[i][result_submitter]
                        else:
                            original_submitter = task_data['resultSubmitter']
                            if original_submitter in task_results[i]:
                                task_data['submittedResult'] = task_results[i][original_submitter]
                            elif task_results[i]:
                                first_key = list(task_results[i].keys())[0]
                                task_data['submittedResult'] = task_results[i][first_key]
                    
                    # 过滤已删除的任务
                    if i not in deleted_tasks:
                        tasks.append(task_data)
            except:
                continue
        
        return jsonify({'success': True, 'tasks': tasks})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/tasks/<int:task_id>/result', methods=['GET'])
def get_task_result(task_id):
    """获取任务的审核结果"""
    try:
        if task_id in task_results:
            # 返回所有提交者的结果
            return jsonify({
                'success': True,
                'results': task_results[task_id]
            })
        else:
            return jsonify({
                'success': True,
                'results': {}
            })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/tasks/<int:task_id>/delete', methods=['POST'])
@require_auth
def delete_task(task_id):
    """删除任务（软删除，仅从本地数据中标记为已删除）
    
    注意：链上的任务无法删除，只能标记为已删除，前端会过滤掉已删除的任务
    """
    try:
        user_id = session.get('user_id')
        user_data = user_sessions[user_id]
        user_address = user_data['address']
        
        # 检查任务是否存在
        if task_id not in task_inputs:
            return jsonify({'error': '任务不存在'}), 404
        
        # 检查任务是否已被删除
        if task_id in deleted_tasks:
            return jsonify({'error': '任务已被删除'}), 400
        
        # 获取删除原因（可选）
        data = request.json or {}
        reason = data.get('reason', '用户删除')
        
        # 标记任务为已删除
        w3 = Web3(Web3.HTTPProvider(RPC_URL))
        current_block = w3.eth.get_block('latest')
        deleted_tasks[task_id] = {
            'deleted_by': user_address,
            'deleted_at': current_block['timestamp'],
            'reason': reason
        }
        save_json_file(DELETED_TASKS_FILE, deleted_tasks)
        
        return jsonify({
            'success': True,
            'message': f'任务 #{task_id} 已删除',
            'task_id': task_id
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def auto_settle_challenges():
    """自动结算所有符合条件的挑战（后台任务）"""
    if not AUTO_SETTLE_ENABLED:
        return
    
    try:
        # 使用系统账户进行自动结算
        system_private_key = ANVIL_DEFAULT_ACCOUNT['private_key']
        
        # 创建临时客户端来获取ABI
        temp_client = VACPClient(RPC_URL, REGISTRY_ADDRESS, JUDGE_ADDRESS, None)
        w3 = Web3(Web3.HTTPProvider(RPC_URL))
        
        # 检查合约是否已部署
        code = w3.eth.get_code(Web3.to_checksum_address(JUDGE_ADDRESS))
        if code == b'':
            return  # 合约未部署，跳过
        
        judge = w3.eth.contract(
            address=Web3.to_checksum_address(JUDGE_ADDRESS),
            abi=temp_client._load_judge_abi()
        )
        
        # 获取挑战总数
        try:
            challenge_count = judge.functions.challengeCount().call()
        except:
            return  # 无法获取挑战数量，跳过本次检查
        
        # 检查每个挑战
        for challenge_id in range(challenge_count):
            # 跳过已缓存的已结算挑战
            if challenge_id in settled_challenges_cache:
                continue
            
            try:
                # 获取挑战信息
                challenge = judge.functions.getChallengeDetailed(challenge_id).call()
                status = challenge[3]  # 挑战状态：0=Pending, 1=Voting, 2=Settled
                
                # 只处理 Voting 状态的挑战
                if status != 1:
                    if status == 2:
                        # 已结算，加入缓存
                        settled_challenges_cache.add(challenge_id)
                    continue
                
                # 检查投票是否完成
                jurors = judge.functions.getChallengeJurors(challenge_id).call()
                votes_for_challenger = challenge[4]
                votes_for_submitter = challenge[5]
                total_votes = votes_for_challenger + votes_for_submitter
                
                # 检查是否所有陪审团都已投票（应该是3个）
                if len(jurors) == 3 and total_votes == 3:
                    # 所有陪审团都已投票，可以自动结算
                    print(f"[AUTO_SETTLE] 检测到挑战 #{challenge_id} 投票已完成，开始自动结算...")
                    
                    # 使用锁防止并发结算
                    with auto_settle_lock:
                        # 再次检查状态（防止并发）
                        challenge_check = judge.functions.getChallengeDetailed(challenge_id).call()
                        if challenge_check[3] == 1:  # 仍然是 Voting 状态
                            # 执行自动结算
                            result = settlement_manager.settle_challenge(challenge_id, system_private_key)
                            
                            if result.get('success'):
                                print(f"[AUTO_SETTLE] ✓ 挑战 #{challenge_id} 自动结算成功！")
                                settled_challenges_cache.add(challenge_id)
                            else:
                                error = result.get('error', 'Unknown error')
                                if '已结算' in error:
                                    # 可能被其他进程结算了
                                    settled_challenges_cache.add(challenge_id)
                                elif '未完成' not in error and '数量不正确' not in error:
                                    # 其他错误，记录但不阻止后续检查
                                    print(f"[AUTO_SETTLE] ⚠️ 挑战 #{challenge_id} 自动结算失败: {error}")
                
            except Exception as e:
                # 单个挑战检查失败，继续检查下一个
                print(f"[AUTO_SETTLE] 检查挑战 #{challenge_id} 时出错: {e}")
                continue
                
    except Exception as e:
        print(f"[AUTO_SETTLE] 自动结算检查出错: {e}")

def auto_settle_worker():
    """自动结算后台工作线程"""
    if not AUTO_SETTLE_ENABLED:
        print("[AUTO_SETTLE] 自动结算功能已禁用")
        return
    
    print(f"[AUTO_SETTLE] 自动结算功能已启用，检查间隔: {AUTO_SETTLE_INTERVAL} 秒")
    
    while True:
        try:
            auto_settle_challenges()
        except Exception as e:
            print(f"[AUTO_SETTLE] 自动结算工作线程出错: {e}")
        
        # 等待指定时间后再次检查
        time.sleep(AUTO_SETTLE_INTERVAL)

@app.route('/api/challenges/<int:challenge_id>/settle', methods=['POST'])
@require_auth
def settle_challenge(challenge_id):
    """手动结算挑战（保留此接口以支持手动结算）"""
    try:
        user_id = session.get('user_id')
        user_data = user_sessions[user_id]
        private_key = user_data['private_key']
        
        # 调用结算管理器进行结算
        result = settlement_manager.settle_challenge(challenge_id, private_key)
        
        # 如果结算成功，更新缓存
        if result.get('success'):
            settled_challenges_cache.add(challenge_id)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': f'挑战 #{challenge_id} 结算成功！',
                'tx_hash': result['tx_hash'],
                'challenger_won': result.get('challenger_won', None)
            })
        else:
            # 根据错误类型返回不同的状态码
            error_msg = result.get('error', 'Unknown error')
            
            if '已结算' in error_msg:
                return jsonify({
                    'success': False,
                    'error': error_msg
                }), 409  # Conflict - 已经结算
            elif '未完成' in error_msg or '状态不正确' in error_msg or '数量不正确' in error_msg:
                return jsonify({
                    'success': False,
                    'error': error_msg
                }), 422  # Unprocessable Entity - 无法处理
            else:
                return jsonify({
                    'success': False,
                    'error': error_msg
                }), 400  # Bad Request
            
    except Exception as e:
        import traceback
        print(f"[ERROR] 结算挑战时发生未预期的错误: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'error': f'服务器内部错误: {str(e)}'}), 500


@app.route('/api/reputation/<address>', methods=['GET'])
def get_reputation(address):
    """获取节点声誉信息"""
    try:
        # 调用结算管理器获取声誉信息
        result = settlement_manager.get_reputation(address)
        
        if result['success']:
            return jsonify({
                'success': True,
                'address': result['address'],
                'reputation': result['reputation']
            })
        else:
            return jsonify({
                'success': False,
                'error': result['error']
            }), 400
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/reputation/<address>/update', methods=['POST'])
def update_reputation(address):
    """更新节点声誉"""
    try:
        data = request.json
        challenge_id = data.get('challenge_id')
        vote_correct = data.get('vote_correct', False)
        is_malicious = data.get('is_malicious', False)
        
        # 验证必要参数
        if challenge_id is None:
            return jsonify({
                'success': False,
                'error': 'Missing challenge_id parameter'
            }), 400
        
        # 调用结算管理器更新声誉
        result = settlement_manager.update_reputation(
            address, challenge_id, vote_correct, is_malicious
        )
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': '声誉更新成功',
                'new_score': result['new_score']
            })
        else:
            return jsonify({
                'success': False,
                'error': result['error']
            }), 400
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# 缓存清理功能已移除，数据现在存储在JSON文件中
# 如需清理数据，请直接删除 backend/data/ 目录下的JSON文件


# ============================================================================
# Model Management API (B组员负责的功能)
# ============================================================================

from agentkit import get_model_registry, AgentRunner

# Initialize model registry
model_registry = get_model_registry(DATA_DIR)


@app.route('/api/models', methods=['GET'])
def list_models():
    """
    List all registered AI models
    
    Query params:
    - task_type: Filter by task type (optional)
    - provider: Filter by provider (optional)
    - status: Filter by status (default: active)
    """
    try:
        task_type = request.args.get('task_type')
        provider = request.args.get('provider')
        status = request.args.get('status', 'active')
        
        models = model_registry.list_models(
            task_type=task_type,
            provider=provider,
            status=status
        )
        
        return jsonify({
            'success': True,
            'models': models,
            'count': len(models)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/models/available', methods=['GET'])
def get_available_api_models():
    """
    获取可用的API模型列表（第三方API代理支持的模型）
    
    Query params:
    - recommended: 只返回推荐模型 (true/false)
    
    返回:
    {
        "success": true,
        "models": {
            "gpt-4o-mini": {
                "name": "GPT-4o Mini",
                "provider": "openai",
                "description": "推荐首选！...",
                "input_price": "0.00105/1K Tokens",
                "output_price": "0.0042/1K Tokens",
                "features": ["支持读图", "响应快"],
                "recommended": true
            },
            ...
        },
        "api_base_url": "https://api.chatanywhere.org/v1"
    }
    """
    try:
        from agentkit import get_available_models, AVAILABLE_MODELS
        
        recommended_only = request.args.get('recommended', 'false').lower() == 'true'
        
        if recommended_only:
            models = get_available_models(recommended_only=True)
        else:
            models = AVAILABLE_MODELS
        
        return jsonify({
            'success': True,
            'models': models,
            'count': len(models),
            'api_base_url': 'https://api.chatanywhere.org/v1',
            'note': '使用这些模型需要设置 OPENAI_API_KEY 和 OPENAI_BASE_URL 环境变量'
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/models/voting', methods=['GET'])
def get_voting_models():
    """
    获取可用于多模型投票的模型列表
    
    返回包含权重信息的模型列表，用于前端多模型选择
    
    Query params:
    - task_type: 任务类型 (默认: content-moderation)
    
    返回:
    {
        "success": true,
        "models": [
            {
                "model_id": "gpt-4o",
                "name": "GPT-4o (OpenAI)",
                "weight": 1.5,
                "description": "最强大的内容审核模型",
                "provider": "openai"
            },
            ...
        ],
        "strategies": ["majority", "weighted", "unanimous", "any"],
        "default_strategy": "weighted"
    }
    """
    try:
        task_type = request.args.get('task_type', 'content-moderation')
        
        # 创建投票器获取模型列表
        voter = create_multi_model_voter()
        models = voter.get_available_models(task_type=task_type)
        
        # 投票策略说明
        strategies = [
            {
                "id": "weighted",
                "name": "加权平均",
                "description": "根据模型权重计算投票结果，推荐使用"
            },
            {
                "id": "majority",
                "name": "多数投票",
                "description": "超过50%的模型同意即通过"
            },
            {
                "id": "unanimous",
                "name": "全票通过",
                "description": "所有模型必须一致同意"
            },
            {
                "id": "any",
                "name": "任意违规",
                "description": "任何一个模型认为违规即判定违规"
            }
        ]
        
        return jsonify({
            'success': True,
            'models': models,
            'count': len(models),
            'strategies': strategies,
            'default_strategy': 'weighted',
            'note': '选择多个模型可以提高判断准确性，但会增加API调用成本'
        })
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/models/<model_id>', methods=['GET'])
def get_model(model_id):
    """Get model details by ID"""
    try:
        model = model_registry.get_model_dict(model_id)
        if model:
            return jsonify({
                'success': True,
                'model': model
            })
        else:
            return jsonify({
                'success': False,
                'error': f"Model '{model_id}' not found"
            }), 404
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/models/register', methods=['POST'])
@require_auth
def register_model():
    """
    Register a new AI model
    
    Body:
    {
        "model_id": "my-custom-model",
        "name": "My Custom Model",
        "provider": "openai",  // openai, local, mock
        "model_path": "gpt-4o",
        "task_types": ["content-moderation"],
        "version": "1.0.0",
        "description": "Description",
        "config": {"temperature": 0.1}
    }
    """
    try:
        data = request.json
        
        # Validate required fields
        required_fields = ['model_id', 'name', 'provider', 'model_path', 'task_types']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f"Missing required field: {field}"
                }), 400
        
        # Get owner from session
        user_id = session.get('user_id')
        owner = user_sessions[user_id]['address'] if user_id in user_sessions else ''
        
        result = model_registry.register_model(
            model_id=data['model_id'],
            name=data['name'],
            provider=data['provider'],
            model_path=data['model_path'],
            task_types=data['task_types'],
            version=data.get('version', '1.0.0'),
            description=data.get('description', ''),
            owner=owner,
            config=data.get('config')
        )
        
        if result['success']:
            return jsonify(result)
        else:
            return jsonify(result), 400
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/models/<model_id>', methods=['PUT'])
@require_auth
def update_model(model_id):
    """Update model information"""
    try:
        data = request.json
        result = model_registry.update_model(model_id, data)
        
        if result['success']:
            return jsonify(result)
        else:
            return jsonify(result), 400
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/models/<model_id>', methods=['DELETE'])
@require_auth
def delete_model(model_id):
    """Delete a model (soft delete)"""
    try:
        result = model_registry.delete_model(model_id)
        
        if result['success']:
            return jsonify(result)
        else:
            return jsonify(result), 400
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/models/<model_id>/verify', methods=['POST'])
def verify_model_hash(model_id):
    """Verify model hash for reproducibility"""
    try:
        data = request.json
        expected_hash = data.get('hash')
        
        if not expected_hash:
            return jsonify({
                'success': False,
                'error': 'Missing hash parameter'
            }), 400
        
        is_valid = model_registry.verify_model_hash(model_id, expected_hash)
        
        return jsonify({
            'success': True,
            'valid': is_valid,
            'model_id': model_id
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ============================================================================
# AI Analysis API (使用注册的模型进行内容分析)
# ============================================================================

@app.route('/api/ai/analyze', methods=['POST'])
def ai_analyze_content():
    """
    Use AI model to analyze content
    
    Body:
    {
        "content": "Text to analyze",
        "model_id": "gpt-4o",  // optional, defaults to best available
        "task_type": "content-moderation"  // optional
    }
    
    Returns:
    {
        "success": true,
        "result": {
            "is_violation": false,
            "violation_status": "合规",
            "violation_type": null,
            "confidence": 0.95,
            "explanation": "...",
            "model_id": "gpt-4o",
            "model_name": "GPT-4o (OpenAI)"
        }
    }
    """
    try:
        data = request.json
        content = data.get('content', '').strip()
        model_id = data.get('model_id')  # Optional
        task_type = data.get('task_type', 'content-moderation')
        
        if not content:
            return jsonify({
                'success': False,
                'error': 'Content is required'
            }), 400
        
        if len(content) < 5:
            return jsonify({
                'success': False,
                'error': 'Content too short (min 5 chars)'
            }), 400
        
        # Get API key from environment or request
        api_key = data.get('api_key') or os.environ.get('OPENAI_API_KEY')
        
        # Create runner with specified model
        runner = AgentRunner(model_id=model_id, api_key=api_key)
        
        # Run analysis
        result = runner.run(content, task_type=task_type)
        
        return jsonify({
            'success': True,
            'input': content,
            'result': result
        })
        
    except Exception as e:
        import traceback
        print(f"[ERROR] AI analysis failed: {e}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/ai/analyze-batch', methods=['POST'])
def ai_analyze_batch():
    """
    Analyze multiple contents in batch
    
    Body:
    {
        "contents": ["text1", "text2", ...],
        "model_id": "gpt-4o"  // optional
    }
    """
    try:
        data = request.json
        contents = data.get('contents', [])
        model_id = data.get('model_id')
        
        if not contents:
            return jsonify({
                'success': False,
                'error': 'Contents array is required'
            }), 400
        
        if len(contents) > 10:
            return jsonify({
                'success': False,
                'error': 'Maximum 10 items per batch'
            }), 400
        
        api_key = data.get('api_key') or os.environ.get('OPENAI_API_KEY')
        runner = AgentRunner(model_id=model_id, api_key=api_key)
        
        results = []
        for content in contents:
            if content and len(content) >= 5:
                result = runner.run(content)
                results.append({
                    'input': content,
                    'result': result
                })
            else:
                results.append({
                    'input': content,
                    'result': None,
                    'error': 'Content too short or empty'
                })
        
        return jsonify({
            'success': True,
            'results': results,
            'count': len(results)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/tasks/<int:task_id>/ai-analyze', methods=['POST'])
def ai_analyze_task(task_id):
    """
    Use AI to analyze a specific task's content
    
    Body:
    {
        "model_id": "gpt-4o"  // optional
    }
    """
    try:
        # Get task input text
        if task_id not in task_inputs:
            return jsonify({
                'success': False,
                'error': f'Task #{task_id} input text not found'
            }), 404
        
        input_text = task_inputs[task_id]
        
        data = request.json or {}
        model_id = data.get('model_id')
        api_key = data.get('api_key') or os.environ.get('OPENAI_API_KEY')
        
        runner = AgentRunner(model_id=model_id, api_key=api_key)
        result = runner.run(input_text)
        
        return jsonify({
            'success': True,
            'task_id': task_id,
            'input_text': input_text,
            'result': result
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


if __name__ == '__main__':
    print(f"[STARTUP] VACP Backend API Server")
    print(f"[CONFIG] Registry: {REGISTRY_ADDRESS}")
    print(f"[CONFIG] Judge: {JUDGE_ADDRESS}")
    print(f"[CONFIG] RPC: {RPC_URL}")
    print(f"[CONFIG] 数据存储目录: {DATA_DIR}")
    print(f"   - 任务输入: {TASK_INPUTS_FILE}")
    print(f"   - 用户会话: {USER_SESSIONS_FILE}")
    print(f"[CONFIG] OpenAI API: {'已配置' if OPENAI_API_KEY and OPENAI_API_KEY != 'YOUR_OPENAI_API_KEY' else '⚠️ 未配置（将使用规则引擎降级）'}")
    if OPENAI_API_KEY and OPENAI_API_KEY != 'YOUR_OPENAI_API_KEY':
        print(f"   API Base URL: {OPENAI_BASE_URL}")
    else:
        print(f"   提示: 请在 backend/.env 文件中设置 OPENAI_API_KEY")
    print(f"[CONFIG] 自动结算: {'启用' if AUTO_SETTLE_ENABLED else '禁用'}")
    if AUTO_SETTLE_ENABLED:
        print(f"   检查间隔: {AUTO_SETTLE_INTERVAL} 秒")
    
    # 验证配置
    config_module.validate_config()
    
    # 启动自动结算后台线程
    if AUTO_SETTLE_ENABLED:
        settle_thread = threading.Thread(target=auto_settle_worker, daemon=True)
        settle_thread.start()
        print(f"[AUTO_SETTLE] 自动结算后台线程已启动")
    
    print(f"[INFO] Server running on http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)

