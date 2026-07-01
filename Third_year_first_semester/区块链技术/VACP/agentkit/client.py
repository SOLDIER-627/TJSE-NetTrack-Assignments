"""
VACPClient: Blockchain interaction client for VACP
"""

from web3 import Web3
from typing import Optional, Dict, Any
from eth_account import Account
import json


class VACPClient:
    """Client for interacting with VACP smart contracts"""
    
    def __init__(self, rpc_url: str, registry_address: str, judge_address: str, 
                 private_key: Optional[str] = None):
        """
        Initialize VACP client
        
        Args:
            rpc_url: Ethereum RPC URL
            registry_address: VACPRegistry contract address
            judge_address: VACPJudge contract address
            private_key: Private key for signing transactions
        """
        self.w3 = Web3(Web3.HTTPProvider(rpc_url))
        if not self.w3.is_connected():
            raise ConnectionError("Failed to connect to RPC")
        
        # Normalize addresses (remove double 0x, ensure checksum format)
        registry_address = registry_address.replace("0x0x", "0x") if registry_address.startswith("0x0x") else registry_address
        judge_address = judge_address.replace("0x0x", "0x") if judge_address.startswith("0x0x") else judge_address
        
        self.registry_address = Web3.to_checksum_address(registry_address)
        self.judge_address = Web3.to_checksum_address(judge_address)
        self.account = Account.from_key(private_key) if private_key else None
        
        # Load contract ABIs
        self.registry_abi = self._load_registry_abi()
        self.judge_abi = self._load_judge_abi()
        
        self.registry = self.w3.eth.contract(
            address=self.registry_address,
            abi=self.registry_abi
        )
        self.judge = self.w3.eth.contract(
            address=self.judge_address,
            abi=self.judge_abi
        )
    
    def _load_registry_abi(self) -> list:
        """Load VACPRegistry ABI"""
        return [
            {
                "inputs": [{"internalType": "bytes32", "name": "taskHash", "type": "bytes32"}],
                "name": "registerTask",
                "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
                "stateMutability": "payable",
                "type": "function"
            },
            {
                "inputs": [
                    {"internalType": "uint256", "name": "taskId", "type": "uint256"},
                    {"internalType": "bytes32", "name": "resultHash", "type": "bytes32"}
                ],
                "name": "submitResult",
                "outputs": [],
                "stateMutability": "nonpayable",
                "type": "function"
            },
            {
                "inputs": [],
                "name": "taskCount",
                "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
                "name": "tasks",
                "outputs": [
                    {"internalType": "bytes32", "name": "taskHash", "type": "bytes32"},
                    {"internalType": "address", "name": "submitter", "type": "address"},
                    {"internalType": "uint256", "name": "stakeAmount", "type": "uint256"},
                    {"internalType": "uint8", "name": "status", "type": "uint8"},
                    {"internalType": "uint256", "name": "createdAt", "type": "uint256"},
                    {"internalType": "bytes32", "name": "resultHash", "type": "bytes32"},
                    {"internalType": "address", "name": "resultSubmitter", "type": "address"}
                ],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "uint256", "name": "taskId", "type": "uint256"}],
                "name": "getTask",
                "outputs": [
                    {
                        "components": [
                            {"internalType": "bytes32", "name": "taskHash", "type": "bytes32"},
                            {"internalType": "address", "name": "submitter", "type": "address"},
                            {"internalType": "uint256", "name": "stakeAmount", "type": "uint256"},
                            {"internalType": "uint8", "name": "status", "type": "uint8"},
                            {"internalType": "uint256", "name": "createdAt", "type": "uint256"},
                            {"internalType": "bytes32", "name": "resultHash", "type": "bytes32"},
                            {"internalType": "address", "name": "resultSubmitter", "type": "address"}
                        ],
                        "internalType": "struct VACPRegistry.Task",
                        "name": "",
                        "type": "tuple"
                    }
                ],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "anonymous": False,
                "inputs": [
                    {"indexed": True, "internalType": "uint256", "name": "taskId", "type": "uint256"},
                    {"indexed": True, "internalType": "bytes32", "name": "taskHash", "type": "bytes32"},
                    {"indexed": True, "internalType": "address", "name": "submitter", "type": "address"},
                    {"indexed": False, "internalType": "uint256", "name": "stakeAmount", "type": "uint256"}
                ],
                "name": "TaskRegistered",
                "type": "event"
            },
            {
                "anonymous": False,
                "inputs": [
                    {"indexed": True, "internalType": "uint256", "name": "taskId", "type": "uint256"},
                    {"indexed": True, "internalType": "bytes32", "name": "resultHash", "type": "bytes32"},
                    {"indexed": True, "internalType": "address", "name": "submitter", "type": "address"}
                ],
                "name": "ResultSubmitted",
                "type": "event"
            },
            {
                "anonymous": False,
                "inputs": [
                    {"indexed": True, "internalType": "uint256", "name": "taskId", "type": "uint256"},
                    {"indexed": False, "internalType": "uint8", "name": "newStatus", "type": "uint8"}
                ],
                "name": "TaskStatusUpdated",
                "type": "event"
            }
        ]
    
    def _load_judge_abi(self) -> list:
        """Load VACPJudge ABI"""
        return [
            {
                "inputs": [
                    {"internalType": "uint256", "name": "taskId", "type": "uint256"},
                    {"internalType": "bytes32", "name": "claimedResultHash", "type": "bytes32"}
                ],
                "name": "challengeResult",
                "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
                "stateMutability": "payable",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "address", "name": "who", "type": "address"}],
                "name": "getRequiredChallengerStake",
                "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "address", "name": "who", "type": "address"}],
                "name": "getCreditScore",
                "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [
                    {"internalType": "uint256", "name": "challengeId", "type": "uint256"},
                    {"internalType": "bytes32", "name": "voteHash", "type": "bytes32"}
                ],
                "name": "submitJurorVote",
                "outputs": [],
                "stateMutability": "nonpayable",
                "type": "function"
            },
            {
                "inputs": [],
                "name": "registerAsJuror",
                "outputs": [],
                "stateMutability": "payable",
                "type": "function"
            },
            {
                "inputs": [],
                "name": "challengeCount",
                "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "uint256", "name": "challengeId", "type": "uint256"}],
                "name": "getChallenge",
                "outputs": [
                    {"internalType": "uint256", "name": "taskId", "type": "uint256"},
                    {"internalType": "address", "name": "challenger", "type": "address"},
                    {"internalType": "address", "name": "resultSubmitter", "type": "address"},
                    {"internalType": "uint8", "name": "status", "type": "uint8"},
                    {"internalType": "uint256", "name": "votesForChallenger", "type": "uint256"},
                    {"internalType": "uint256", "name": "votesForSubmitter", "type": "uint256"}
                ],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "uint256", "name": "challengeId", "type": "uint256"}],
                "name": "getChallengeDetailed",
                "outputs": [
                    {"internalType": "uint256", "name": "taskId", "type": "uint256"},
                    {"internalType": "address", "name": "challenger", "type": "address"},
                    {"internalType": "address", "name": "resultSubmitter", "type": "address"},
                    {"internalType": "uint8", "name": "status", "type": "uint8"},
                    {"internalType": "uint256", "name": "votesForChallenger", "type": "uint256"},
                    {"internalType": "uint256", "name": "votesForSubmitter", "type": "uint256"},
                    {"internalType": "uint256", "name": "challengerStake", "type": "uint256"}
                ],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "anonymous": False,
                "inputs": [
                    {"indexed": True, "internalType": "uint256", "name": "challengeId", "type": "uint256"},
                    {"indexed": True, "internalType": "uint256", "name": "taskId", "type": "uint256"},
                    {"indexed": True, "internalType": "address", "name": "challenger", "type": "address"},
                    {"indexed": False, "internalType": "address", "name": "resultSubmitter", "type": "address"}
                ],
                "name": "ChallengeCreated",
                "type": "event"
            },
            {
                "anonymous": False,
                "inputs": [
                    {"indexed": True, "internalType": "uint256", "name": "challengeId", "type": "uint256"},
                    {"indexed": False, "internalType": "address[]", "name": "jurors", "type": "address[]"}
                ],
                "name": "JurorsSelected",
                "type": "event"
            },
            {
                "anonymous": False,
                "inputs": [
                    {"indexed": True, "internalType": "uint256", "name": "challengeId", "type": "uint256"},
                    {"indexed": True, "internalType": "address", "name": "juror", "type": "address"},
                    {"indexed": False, "internalType": "bytes32", "name": "voteHash", "type": "bytes32"}
                ],
                "name": "JurorVoted",
                "type": "event"
            },
            {
                "anonymous": False,
                "inputs": [
                    {"indexed": True, "internalType": "uint256", "name": "challengeId", "type": "uint256"},
                    {"indexed": False, "internalType": "bool", "name": "challengerWon", "type": "bool"},
                    {"indexed": False, "internalType": "uint256", "name": "penaltyAmount", "type": "uint256"},
                    {"indexed": False, "internalType": "uint256", "name": "rewardAmount", "type": "uint256"}
                ],
                "name": "ChallengeSettled",
                "type": "event"
            },
            {
                "anonymous": False,
                "inputs": [
                    {"indexed": True, "internalType": "uint256", "name": "challengeId", "type": "uint256"}
                ],
                "name": "AllJurorsVoted",
                "type": "event"
            },
            {
                "inputs": [{"internalType": "uint256", "name": "challengeId", "type": "uint256"}],
                "name": "getChallengeJurors",
                "outputs": [{"internalType": "address[]", "name": "", "type": "address[]"}],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "uint256", "name": "challengeId", "type": "uint256"}],
                "name": "settleChallenge",
                "outputs": [],
                "stateMutability": "nonpayable",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
                "name": "challenges",
                "outputs": [
                    {"internalType": "uint256", "name": "taskId", "type": "uint256"},
                    {"internalType": "address", "name": "challenger", "type": "address"},
                    {"internalType": "address", "name": "resultSubmitter", "type": "address"},
                    {"internalType": "bytes32", "name": "claimedResultHash", "type": "bytes32"},
                    {"internalType": "uint8", "name": "status", "type": "uint8"},
                    {"internalType": "uint256", "name": "createdAt", "type": "uint256"},
                    {"internalType": "uint256", "name": "settledAt", "type": "uint256"},
                    {"internalType": "uint256", "name": "jurorCount", "type": "uint256"},
                    {"internalType": "uint256", "name": "challengerStake", "type": "uint256"}
                ],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "uint256", "name": "index", "type": "uint256"}],
                "name": "jurorPool",
                "outputs": [{"internalType": "address", "name": "", "type": "address"}],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "anonymous": False,
                "inputs": [
                    {"indexed": True, "internalType": "uint256", "name": "taskId", "type": "uint256"},
                    {"indexed": True, "internalType": "address", "name": "to", "type": "address"},
                    {"indexed": False, "internalType": "uint256", "name": "amount", "type": "uint256"}
                ],
                "name": "TaskStakeTransferred",
                "type": "event"
            },
            {
                "anonymous": False,
                "inputs": [
                    {"indexed": True, "internalType": "uint256", "name": "taskId", "type": "uint256"},
                    {"indexed": False, "internalType": "uint256", "name": "stakeAmount", "type": "uint256"},
                    {"indexed": False, "internalType": "uint8", "name": "status", "type": "uint8"}
                ],
                "name": "DebugTaskInfo",
                "type": "event"
            },
            {
                "anonymous": False,
                "inputs": [
                    {"indexed": False, "internalType": "address", "name": "to", "type": "address"},
                    {"indexed": False, "internalType": "uint256", "name": "amount", "type": "uint256"},
                    {"indexed": False, "internalType": "string", "name": "reason", "type": "string"}
                ],
                "name": "FundsTransferred",
                "type": "event"
            }
        ]
    
    def _get_account(self):
        """Get account for transactions"""
        if not self.account:
            raise ValueError("No account configured. Provide private_key in constructor.")
        return self.account
    
    def _get_raw_transaction(self, signed_tx):
        """Extract raw transaction from signed transaction object"""
        # Handle different eth_account versions
        if isinstance(signed_tx, dict):
            return signed_tx.get('rawTransaction') or signed_tx.get('raw_transaction')
        
        # Try common attribute names (raw_transaction is the correct one for eth_account)
        for attr in ['raw_transaction', 'rawTransaction', 'rawTransactionHex']:
            if hasattr(signed_tx, attr):
                value = getattr(signed_tx, attr)
                if isinstance(value, bytes):
                    return value
                elif isinstance(value, str) and value.startswith('0x'):
                    return bytes.fromhex(value[2:])
                return value
        
        # Fallback: try to access transaction and encode
        if hasattr(signed_tx, 'transaction'):
            import rlp
            return rlp.encode(signed_tx.transaction)
        
        # Last resort: try to convert to bytes
        try:
            return bytes(signed_tx)
        except:
            raise ValueError(f"Cannot extract rawTransaction from {type(signed_tx)}, attributes: {[x for x in dir(signed_tx) if not x.startswith('_')]}")
    
    def register_task(self, task_hash: bytes, stake_amount: int) -> int:
        """Register a new AI task"""
        account = self._get_account()
        
        # Get current task count before registration (fallback method)
        try:
            task_count_before = self.registry.functions.taskCount().call()
        except:
            task_count_before = 0
        
        tx = self.registry.functions.registerTask(task_hash).build_transaction({
            "from": account.address,
            "value": stake_amount,
            "nonce": self.w3.eth.get_transaction_count(account.address),
            "gas": 200000,
            "gasPrice": self.w3.eth.gas_price
        })
        
        signed_tx = account.sign_transaction(tx)
        raw_tx = self._get_raw_transaction(signed_tx)
        tx_hash = self.w3.eth.send_raw_transaction(raw_tx)
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        
        # Try to process events first
        try:
            events = self.registry.events.TaskRegistered().process_receipt(receipt)
            if events and len(events) > 0:
                return events[0].args.taskId
        except Exception as e:
            pass
        
        # Fallback: get task count after registration
        try:
            task_count_after = self.registry.functions.taskCount().call()
            if task_count_after > task_count_before:
                return task_count_after - 1
        except:
            pass
        
        # Last resort: try to find task by hash in recent tasks
        try:
            for i in range(max(0, task_count_before), task_count_before + 10):
                try:
                    task = self.registry.functions.tasks(i).call()
                    if len(task) > 0 and task[0] == task_hash:
                        return i
                except:
                    continue
        except:
            pass
        
        # If all else fails, return task_count_before (should be the new task ID)
        return task_count_before
    
    def submit_result(self, task_id: int, result_hash: bytes) -> str:
        """Submit a result for a task"""
        account = self._get_account()
        
        # Pre-flight check: verify task status
        try:
            task = self.get_task(task_id)
            if task['status'] != 0:  # Registered = 0
                raise Exception(f"任务状态不正确: {task['status']} (需要: 0=Registered)")
        except Exception as e:
            print(f"⚠️ 任务检查失败: {e}")
        
        # Estimate gas first
        try:
            gas_estimate = self.registry.functions.submitResult(task_id, result_hash).estimate_gas({'from': account.address})
            gas_limit = int(gas_estimate * 1.2)  # 增加20%的缓冲
            print(f"📊 Gas估算: {gas_estimate}, 使用限制: {gas_limit}")
        except Exception as e:
            # 如果估算失败，使用默认值
            gas_limit = 200000
            print(f"⚠️  Gas估算失败，使用默认值: {gas_limit}")
            # 尝试从错误中获取信息
            error_str = str(e)
            if "Task not in Registered status" in error_str:
                raise Exception(f"❌ 任务状态不正确！任务 #{task_id} 的状态不是 Registered。当前状态: {task.get('status', 'N/A')} (0=Registered, 1=Executed, 2=Challenged, 3=Settled)")
            elif "Invalid result hash" in error_str:
                raise Exception(f"❌ 结果哈希无效！")
            else:
                raise Exception(f"❌ 交易预检查失败: {error_str}")
        
        tx = self.registry.functions.submitResult(task_id, result_hash).build_transaction({
            "from": account.address,
            "nonce": self.w3.eth.get_transaction_count(account.address),
            "gas": gas_limit,
            "gasPrice": self.w3.eth.gas_price
        })
        
        signed_tx = account.sign_transaction(tx)
        raw_tx = self._get_raw_transaction(signed_tx)
        tx_hash = self.w3.eth.send_raw_transaction(raw_tx)
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        
        # Check if transaction succeeded
        if receipt.status != 1:
            error_msg = f"❌ 提交结果交易失败: {tx_hash.hex()}\n"
            error_msg += f"Gas使用: {receipt.get('gasUsed', 'N/A')} / {tx.get('gas', 'N/A')}\n"
            
            # Try to get revert reason by simulating the call
            try:
                self.registry.functions.submitResult(task_id, result_hash).call({'from': account.address})
            except Exception as e:
                error_str = str(e)
                if "Task not in Registered status" in error_str:
                    error_msg += f"❌ 任务状态不正确！\n"
                    error_msg += f"   任务 #{task_id} 的状态不是 Registered。\n"
                    error_msg += f"   当前状态: {task.get('status', 'N/A')} (0=Registered, 1=Executed, 2=Challenged, 3=Settled)\n"
                    error_msg += f"   可能原因：任务已经被提交过结果，或者状态已被修改。\n"
                elif "Invalid result hash" in error_str:
                    error_msg += f"❌ 结果哈希无效！\n"
                elif "Invalid task ID" in error_str:
                    error_msg += f"❌ 任务ID无效！任务 #{task_id} 不存在。\n"
                else:
                    error_msg += f"错误原因: {error_str}\n"
            
            raise Exception(error_msg)
        
        return tx_hash.hex()
    
    def challenge_result(self, task_id: int, claimed_result_hash: bytes, stake_amount_eth: float) -> int:
        """Challenge a submitted result
        
        Args:
            task_id: The ID of the task
            claimed_result_hash: The result hash claimed by challenger
            stake_amount_eth: Stake amount in ETH (dynamic value based on user reputation)
        """
        account = self._get_account()
        
        # Convert stake amount to wei
        stake_wei = self.w3.to_wei(stake_amount_eth, 'ether')
        
        # Pre-flight checks
        try:
            task = self.get_task(task_id)
            print(f"📋 任务状态检查: {task['status']} (需要: Executed)")
            if task['status'] != 1:  # Executed = 1
                raise Exception(f"任务状态不正确: {task['status']} (需要: 1=Executed)")
        except Exception as e:
            print(f"⚠️ 任务检查失败: {e}")
        
        # Pre-flight checks: verify conditions before creating challenge
        # Note: Some web3.py versions don't support value parameter in estimate_gas/call
        # So we check conditions separately without using value parameter
        
        # Check task status (already done above)
        
        # Check if there are enough jurors
        try:
            juror_count = self.judge.functions.jurorPool().call()
            if len(juror_count) < 3:
                raise Exception(
                    f"❌ 陪审团数量不足！\n"
                    f"   需要至少3个陪审团才能创建挑战。\n"
                    f"   当前陪审团数量: {len(juror_count)}\n"
                    f"   请运行: python3 register_jurors.py"
                )
        except Exception as e:
            error_str = str(e)
            if "陪审团数量不足" in error_str:
                raise
            # If we can't check jurors, we'll let the transaction fail and catch the error
        
        # Check if result hash matches (challenger must provide different result)
        try:
            task = self.get_task(task_id)
            submitted_result_hash = task.get('resultHash')
            if submitted_result_hash:
                # Convert hex string to bytes for comparison
                if isinstance(submitted_result_hash, str):
                    if submitted_result_hash.startswith('0x'):
                        submitted_bytes = bytes.fromhex(submitted_result_hash[2:])
                    else:
                        submitted_bytes = bytes.fromhex(submitted_result_hash)
                else:
                    submitted_bytes = submitted_result_hash
                
                if claimed_result_hash == submitted_bytes:
                    raise Exception(
                        f"❌ 结果哈希匹配！\n"
                        f"   挑战者的结果哈希必须与链上已提交的不同。\n"
                        f"   请运行AI分析获取不同的结果。"
                    )
        except Exception as e:
            error_str = str(e)
            if "结果哈希匹配" in error_str:
                raise
            # If check fails, continue (will be caught by transaction)
        
        # Check stake amount - now supports dynamic range
        if stake_amount_eth < 0.05 or stake_amount_eth > 0.15:
            raise Exception(
                f"❌ 挑战者质押金额超出有效范围！\n"
                f"   有效范围: 0.05 ETH - 0.15 ETH\n"
                f"   当前质押金额: {stake_amount_eth} ETH"
            )
        
        # Get challenge count before creating challenge
        challenge_count_before = self.judge.functions.challengeCount().call()
        
        tx = self.judge.functions.challengeResult(task_id, claimed_result_hash).build_transaction({
            "from": account.address,
            "nonce": self.w3.eth.get_transaction_count(account.address),
            "value": stake_wei,  # 添加质押金额
            "gas": 500000,  # Increased gas limit for juror selection
            "gasPrice": self.w3.eth.gas_price
        })
        
        signed_tx = account.sign_transaction(tx)
        raw_tx = self._get_raw_transaction(signed_tx)
        tx_hash = self.w3.eth.send_raw_transaction(raw_tx)
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        
        # Check if transaction succeeded
        if receipt.status != 1:
            error_msg = f"❌ 挑战交易失败: {tx_hash.hex()}\n"
            error_msg += f"Gas使用: {receipt.get('gasUsed', 'N/A')} / {tx.get('gas', 'N/A')}\n"
            
            # Try to get revert reason by estimating gas (call() doesn't support value parameter)
            try:
                self.judge.functions.challengeResult(task_id, claimed_result_hash).estimate_gas({
                    'from': account.address,
                    'value': stake_wei
                })
            except Exception as e:
                error_str = str(e)
                if "Challenger stake out of valid range" in error_str:
                    error_msg += f"❌ 挑战者质押金额超出有效范围！\n"
                    error_msg += f"   有效范围: 0.05 ETH - 0.15 ETH\n"
                    error_msg += f"   当前质押金额: {stake_amount_eth} ETH\n"
                elif "Not enough jurors" in error_str:
                    error_msg += f"❌ 陪审团数量不足！\n"
                    error_msg += f"   需要至少3个陪审团才能创建挑战。\n"
                    error_msg += f"   请运行: python3 register_jurors.py\n"
                elif "Task not in Executed status" in error_str:
                    error_msg += f"❌ 任务状态不正确！\n"
                    error_msg += f"   任务 #{task_id} 的状态不是 Executed。\n"
                elif "Task not in Challenged status" in error_str:
                    error_msg += f"❌ 任务状态不是Challenged！\n"
                    error_msg += f"   在转移资金前必须将任务状态更新为Challenged。\n"
                elif "Result hash matches" in error_str:
                    error_msg += f"❌ 结果哈希匹配！\n"
                    error_msg += f"   挑战者的结果哈希必须与链上已提交的不同。\n"
                elif "execution reverted" in error_str.lower():
                    error_msg += f"❌ 合约执行失败！\n"
                    error_msg += f"   合约在执行过程中遇到了错误并回滚。\n"
                    error_msg += f"   详细错误: {error_str}\n"
                else:
                    error_msg += f"错误原因: {error_str}\n"
            
            # Check task status and result hash
            try:
                task = self.get_task(task_id)
                error_msg += f"\n任务详情:\n"
                error_msg += f"  状态: {task['status']} (0=Registered, 1=Executed, 2=Challenged, 3=Settled)\n"
                
                task_result_hash = task.get('resultHash')
                if task_result_hash:
                    # Convert to bytes for comparison
                    if isinstance(task_result_hash, str):
                        if task_result_hash.startswith('0x'):
                            task_result_hash_bytes = bytes.fromhex(task_result_hash[2:])
                        else:
                            task_result_hash_bytes = bytes.fromhex(task_result_hash)
                    else:
                        task_result_hash_bytes = task_result_hash
                    
                    error_msg += f"  链上结果哈希: {task_result_hash}\n"
                    error_msg += f"  挑战者声称结果哈希: {claimed_result_hash.hex()}\n"
                    
                    # Check if hashes match
                    if task_result_hash_bytes == claimed_result_hash:
                        error_msg += f"  ⚠️  两个哈希相同！这就是失败的原因。\n"
                        error_msg += f"  解决方案: 挑战者必须声称一个不同的结果哈希。\n"
                    else:
                        error_msg += f"  ✓ 哈希不同，应该可以创建挑战\n"
                else:
                    error_msg += f"  链上结果哈希: None (任务可能未提交结果)\n"
            except Exception as e:
                error_msg += f"\n无法获取任务信息: {e}\n"
                import traceback
                error_msg += f"详细错误: {traceback.format_exc()}\n"
            
            # Check juror count
            try:
                # Try to count jurors by accessing jurorPool array
                juror_count = 0
                i = 0
                while i < 20:  # Check up to 20 jurors
                    try:
                        juror = self.judge.functions.jurorPool(i).call()
                        if juror == "0x0000000000000000000000000000000000000000":
                            break
                        juror_count += 1
                        i += 1
                    except:
                        break
                error_msg += f"\n陪审团数量: {juror_count} (需要至少3个)\n"
                if juror_count < 3:
                    error_msg += f"  ⚠️  陪审团数量不足！请运行: python3 register_jurors.py\n"
            except Exception as e:
                error_msg += f"\n无法检查陪审团数量: {e}\n"
            
            raise Exception(error_msg)
        
        # Process events
        try:
            events = self.judge.events.ChallengeCreated().process_receipt(receipt)
            if events and len(events) > 0:
                challenge_id = events[0].args.challengeId
                print(f"✓ ChallengeCreated事件解析成功: Challenge ID = {challenge_id}")
                return challenge_id
        except Exception as e:
            print(f"⚠ Warning: 事件解析失败: {e}")
        
        # Fallback: get challenge ID from challengeCount
        challenge_count_after = self.judge.functions.challengeCount().call()
        if challenge_count_after > challenge_count_before:
            challenge_id = challenge_count_after - 1
            print(f"✓ 使用fallback机制: Challenge ID = {challenge_id} (从challengeCount推断)")
            return challenge_id
        else:
            raise Exception("挑战创建失败: challengeCount未增加")
    
    def get_task(self, task_id: int) -> Dict[str, Any]:
        """Get task details"""
        task = self.registry.functions.getTask(task_id).call()
        return {
            "taskHash": task[0].hex(),
            "submitter": task[1],
            "stakeAmount": task[2],
            "status": task[3],
            "createdAt": task[4],
            "resultHash": task[5].hex() if task[5] != b'\x00' * 32 else None,
            "resultSubmitter": task[6],
            "resultSubmittedAt": task[7] if len(task) > 7 else 0
        }
    
    def refund_stake_if_no_challenge(self, task_id: int) -> str:
        """Refund stake if challenge period has passed without challenge
        
        Args:
            task_id: The ID of the task
            
        Returns:
            Transaction hash
        """
        account = self._get_account()
        
        tx = self.registry.functions.refundStakeIfNoChallenge(task_id).build_transaction({
            "from": account.address,
            "nonce": self.w3.eth.get_transaction_count(account.address),
            "gas": 100000,
            "gasPrice": self.w3.eth.gas_price
        })
        
        signed_tx = account.sign_transaction(tx)
        raw_tx = self._get_raw_transaction(signed_tx)
        tx_hash = self.w3.eth.send_raw_transaction(raw_tx)
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        
        if receipt.status != 1:
            raise Exception(f"退回质押金交易失败: {tx_hash.hex()}")
        
        return tx_hash.hex()
    
    def register_as_juror(self, stake_amount: int) -> str:
        """Register as a potential juror"""
        account = self._get_account()
        
        tx = self.judge.functions.registerAsJuror().build_transaction({
            "from": account.address,
            "value": stake_amount,
            "nonce": self.w3.eth.get_transaction_count(account.address),
            "gas": 100000,
            "gasPrice": self.w3.eth.gas_price
        })
        
        signed_tx = account.sign_transaction(tx)
        raw_tx = self._get_raw_transaction(signed_tx)
        tx_hash = self.w3.eth.send_raw_transaction(raw_tx)
        self.w3.eth.wait_for_transaction_receipt(tx_hash)

        return tx_hash.hex()

    def settle_challenge(self, challenge_id, private_key=None):
        """
        结算挑战
        
        Args:
            challenge_id (int): 挑战ID
            private_key (str, optional): 私钥，如果不提供则使用实例的账户
            
        Returns:
            str: 交易哈希
        """
        # 如果提供了私钥，则使用它创建账户；否则使用实例中的账户
        if private_key:
            account = self.w3.eth.account.from_key(private_key)
        elif self.account:
            account = self.account
        else:
            raise ValueError("需要提供私钥或在初始化时设置私钥")
        
        # 检查合约余额
        contract_balance = self.w3.eth.get_balance(self.judge_address)
        print(f"[DEBUG] 合约地址 {self.judge_address} 余额: {self.w3.from_wei(contract_balance, 'ether')} ETH")
        
        # 构造交易
        nonce = self.w3.eth.get_transaction_count(account.address)
        gas_price = self.w3.eth.gas_price
        
        tx = {
            'from': account.address,
            'to': self.judge_address,
            'nonce': nonce,
            'gasPrice': gas_price,
            'gas': 500000,  # 增加gas限制
            'data': self.judge.functions.settleChallenge(challenge_id).build_transaction({
                'nonce': nonce,
                'gasPrice': gas_price,
                'gas': 500000
            })['data']
        }
        
        print(f"[DEBUG] 交易详情: From={account.address}, To={self.judge_address}")
        
        # 签名并发送交易
        signed_tx = account.sign_transaction(tx)
        raw_tx = self._get_raw_transaction(signed_tx)
        tx_hash = self.w3.eth.send_raw_transaction(raw_tx)
        print(f"[DEBUG] 交易已发送，哈希: {tx_hash.hex()}")
        
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        print(f"[DEBUG] 交易收据状态: {receipt.status}")
        
        if receipt.status != 1:
            # Try to get more details about the failure
            try:
                # Try to call the function to see the revert reason
                print(f"[DEBUG] 尝试调用函数以获取更多错误信息...")
                self.judge.functions.settleChallenge(challenge_id).call({
                    'from': account.address,
                    'gas': 500000
                })
            except Exception as call_error:
                print(f"[DEBUG] 调用函数失败: {str(call_error)}")
                raise Exception(f"结算交易失败，交易哈希: {tx_hash.hex()}, 原因: {str(call_error)}")
            raise Exception(f"结算交易失败，交易哈希: {tx_hash.hex()}")

        return tx_hash.hex()

"""
VACPClient: Blockchain interaction client for VACP
"""

from web3 import Web3
from typing import Optional, Dict, Any
from eth_account import Account
import json


class VACPClient:
    """Client for interacting with VACP smart contracts"""
    
    def __init__(self, rpc_url: str, registry_address: str, judge_address: str, 
                 private_key: Optional[str] = None):
        """
        Initialize VACP client
        
        Args:
            rpc_url: Ethereum RPC URL
            registry_address: VACPRegistry contract address
            judge_address: VACPJudge contract address
            private_key: Private key for signing transactions
        """
        self.w3 = Web3(Web3.HTTPProvider(rpc_url))
        if not self.w3.is_connected():
            raise ConnectionError("Failed to connect to RPC")
        
        # Normalize addresses (remove double 0x, ensure checksum format)
        registry_address = registry_address.replace("0x0x", "0x") if registry_address.startswith("0x0x") else registry_address
        judge_address = judge_address.replace("0x0x", "0x") if judge_address.startswith("0x0x") else judge_address
        
        self.registry_address = Web3.to_checksum_address(registry_address)
        self.judge_address = Web3.to_checksum_address(judge_address)
        self.account = Account.from_key(private_key) if private_key else None
        
        # Load contract ABIs
        self.registry_abi = self._load_registry_abi()
        self.judge_abi = self._load_judge_abi()
        
        self.registry = self.w3.eth.contract(
            address=self.registry_address,
            abi=self.registry_abi
        )
        self.judge = self.w3.eth.contract(
            address=self.judge_address,
            abi=self.judge_abi
        )
    
    def _load_registry_abi(self) -> list:
        """Load VACPRegistry ABI"""
        return [
            {
                "inputs": [{"internalType": "bytes32", "name": "taskHash", "type": "bytes32"}],
                "name": "registerTask",
                "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
                "stateMutability": "payable",
                "type": "function"
            },
            {
                "inputs": [
                    {"internalType": "uint256", "name": "taskId", "type": "uint256"},
                    {"internalType": "bytes32", "name": "resultHash", "type": "bytes32"}
                ],
                "name": "submitResult",
                "outputs": [],
                "stateMutability": "nonpayable",
                "type": "function"
            },
            {
                "inputs": [],
                "name": "taskCount",
                "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
                "name": "tasks",
                "outputs": [
                    {"internalType": "bytes32", "name": "taskHash", "type": "bytes32"},
                    {"internalType": "address", "name": "submitter", "type": "address"},
                    {"internalType": "uint256", "name": "stakeAmount", "type": "uint256"},
                    {"internalType": "uint8", "name": "status", "type": "uint8"},
                    {"internalType": "uint256", "name": "createdAt", "type": "uint256"},
                    {"internalType": "bytes32", "name": "resultHash", "type": "bytes32"},
                    {"internalType": "address", "name": "resultSubmitter", "type": "address"}
                ],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "uint256", "name": "taskId", "type": "uint256"}],
                "name": "getTask",
                "outputs": [
                    {
                        "components": [
                            {"internalType": "bytes32", "name": "taskHash", "type": "bytes32"},
                            {"internalType": "address", "name": "submitter", "type": "address"},
                            {"internalType": "uint256", "name": "stakeAmount", "type": "uint256"},
                            {"internalType": "uint8", "name": "status", "type": "uint8"},
                            {"internalType": "uint256", "name": "createdAt", "type": "uint256"},
                            {"internalType": "bytes32", "name": "resultHash", "type": "bytes32"},
                            {"internalType": "address", "name": "resultSubmitter", "type": "address"}
                        ],
                        "internalType": "struct VACPRegistry.Task",
                        "name": "",
                        "type": "tuple"
                    }
                ],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "anonymous": False,
                "inputs": [
                    {"indexed": True, "internalType": "uint256", "name": "taskId", "type": "uint256"},
                    {"indexed": True, "internalType": "bytes32", "name": "taskHash", "type": "bytes32"},
                    {"indexed": True, "internalType": "address", "name": "submitter", "type": "address"},
                    {"indexed": False, "internalType": "uint256", "name": "stakeAmount", "type": "uint256"}
                ],
                "name": "TaskRegistered",
                "type": "event"
            },
            {
                "anonymous": False,
                "inputs": [
                    {"indexed": True, "internalType": "uint256", "name": "taskId", "type": "uint256"},
                    {"indexed": True, "internalType": "bytes32", "name": "resultHash", "type": "bytes32"},
                    {"indexed": True, "internalType": "address", "name": "submitter", "type": "address"}
                ],
                "name": "ResultSubmitted",
                "type": "event"
            },
            {
                "anonymous": False,
                "inputs": [
                    {"indexed": True, "internalType": "uint256", "name": "taskId", "type": "uint256"},
                    {"indexed": False, "internalType": "uint8", "name": "newStatus", "type": "uint8"}
                ],
                "name": "TaskStatusUpdated",
                "type": "event"
            }
        ]
    
    def _load_judge_abi(self) -> list:
        """Load VACPJudge ABI"""
        return [
            {
                "inputs": [
                    {"internalType": "uint256", "name": "taskId", "type": "uint256"},
                    {"internalType": "bytes32", "name": "claimedResultHash", "type": "bytes32"}
                ],
                "name": "challengeResult",
                "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
                "stateMutability": "payable",
                "type": "function"
            },
            {
                "inputs": [
                    {"internalType": "uint256", "name": "challengeId", "type": "uint256"},
                    {"internalType": "bytes32", "name": "voteHash", "type": "bytes32"}
                ],
                "name": "submitJurorVote",
                "outputs": [],
                "stateMutability": "nonpayable",
                "type": "function"
            },
            {
                "inputs": [],
                "name": "registerAsJuror",
                "outputs": [],
                "stateMutability": "payable",
                "type": "function"
            },
            {
                "inputs": [],
                "name": "challengeCount",
                "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "uint256", "name": "challengeId", "type": "uint256"}],
                "name": "getChallenge",
                "outputs": [
                    {"internalType": "uint256", "name": "taskId", "type": "uint256"},
                    {"internalType": "address", "name": "challenger", "type": "address"},
                    {"internalType": "address", "name": "resultSubmitter", "type": "address"},
                    {"internalType": "uint8", "name": "status", "type": "uint8"},
                    {"internalType": "uint256", "name": "votesForChallenger", "type": "uint256"},
                    {"internalType": "uint256", "name": "votesForSubmitter", "type": "uint256"}
                ],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "uint256", "name": "challengeId", "type": "uint256"}],
                "name": "getChallengeDetailed",
                "outputs": [
                    {"internalType": "uint256", "name": "taskId", "type": "uint256"},
                    {"internalType": "address", "name": "challenger", "type": "address"},
                    {"internalType": "address", "name": "resultSubmitter", "type": "address"},
                    {"internalType": "uint8", "name": "status", "type": "uint8"},
                    {"internalType": "uint256", "name": "votesForChallenger", "type": "uint256"},
                    {"internalType": "uint256", "name": "votesForSubmitter", "type": "uint256"},
                    {"internalType": "uint256", "name": "challengerStake", "type": "uint256"},
                    {"internalType": "uint256", "name": "taskStake", "type": "uint256"}
                ],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "anonymous": False,
                "inputs": [
                    {"indexed": True, "internalType": "uint256", "name": "challengeId", "type": "uint256"},
                    {"indexed": True, "internalType": "uint256", "name": "taskId", "type": "uint256"},
                    {"indexed": True, "internalType": "address", "name": "challenger", "type": "address"},
                    {"indexed": False, "internalType": "address", "name": "resultSubmitter", "type": "address"}
                ],
                "name": "ChallengeCreated",
                "type": "event"
            },
            {
                "anonymous": False,
                "inputs": [
                    {"indexed": True, "internalType": "uint256", "name": "challengeId", "type": "uint256"},
                    {"indexed": False, "internalType": "address[]", "name": "jurors", "type": "address[]"}
                ],
                "name": "JurorsSelected",
                "type": "event"
            },
            {
                "anonymous": False,
                "inputs": [
                    {"indexed": True, "internalType": "uint256", "name": "challengeId", "type": "uint256"},
                    {"indexed": True, "internalType": "address", "name": "juror", "type": "address"},
                    {"indexed": False, "internalType": "bytes32", "name": "voteHash", "type": "bytes32"}
                ],
                "name": "JurorVoted",
                "type": "event"
            },
            {
                "anonymous": False,
                "inputs": [
                    {"indexed": True, "internalType": "uint256", "name": "challengeId", "type": "uint256"},
                    {"indexed": False, "internalType": "bool", "name": "challengerWon", "type": "bool"},
                    {"indexed": False, "internalType": "uint256", "name": "penaltyAmount", "type": "uint256"},
                    {"indexed": False, "internalType": "uint256", "name": "rewardAmount", "type": "uint256"}
                ],
                "name": "ChallengeSettled",
                "type": "event"
            },
            {
                "anonymous": False,
                "inputs": [
                    {"indexed": True, "internalType": "uint256", "name": "challengeId", "type": "uint256"}
                ],
                "name": "AllJurorsVoted",
                "type": "event"
            },
            {
                "inputs": [{"internalType": "uint256", "name": "challengeId", "type": "uint256"}],
                "name": "getChallengeJurors",
                "outputs": [{"internalType": "address[]", "name": "", "type": "address[]"}],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "uint256", "name": "challengeId", "type": "uint256"}],
                "name": "settleChallenge",
                "outputs": [],
                "stateMutability": "nonpayable",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
                "name": "challenges",
                "outputs": [
                    {"internalType": "uint256", "name": "taskId", "type": "uint256"},
                    {"internalType": "address", "name": "challenger", "type": "address"},
                    {"internalType": "address", "name": "resultSubmitter", "type": "address"},
                    {"internalType": "bytes32", "name": "claimedResultHash", "type": "bytes32"},
                    {"internalType": "uint8", "name": "status", "type": "uint8"},
                    {"internalType": "uint256", "name": "createdAt", "type": "uint256"},
                    {"internalType": "uint256", "name": "settledAt", "type": "uint256"},
                    {"internalType": "uint256", "name": "jurorCount", "type": "uint256"},
                    {"internalType": "uint256", "name": "challengerStake", "type": "uint256"}
                ],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "uint256", "name": "index", "type": "uint256"}],
                "name": "jurorPool",
                "outputs": [{"internalType": "address", "name": "", "type": "address"}],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "anonymous": False,
                "inputs": [
                    {"indexed": True, "internalType": "uint256", "name": "taskId", "type": "uint256"},
                    {"indexed": True, "internalType": "address", "name": "to", "type": "address"},
                    {"indexed": False, "internalType": "uint256", "name": "amount", "type": "uint256"}
                ],
                "name": "TaskStakeTransferred",
                "type": "event"
            },
            {
                "anonymous": False,
                "inputs": [
                    {"indexed": False, "internalType": "address", "name": "to", "type": "address"},
                    {"indexed": False, "internalType": "uint256", "name": "amount", "type": "uint256"},
                    {"indexed": False, "internalType": "string", "name": "reason", "type": "string"}
                ],
                "name": "FundsTransferred",
                "type": "event"
            }
        ]
    
    def _get_account(self):
        """Get account for transactions"""
        if not self.account:
            raise ValueError("No account configured. Provide private_key in constructor.")
        return self.account
    
    def _get_raw_transaction(self, signed_tx):
        """Extract raw transaction from signed transaction object"""
        # Handle different eth_account versions
        if isinstance(signed_tx, dict):
            return signed_tx.get('rawTransaction') or signed_tx.get('raw_transaction')
        
        # Try common attribute names (raw_transaction is the correct one for eth_account)
        for attr in ['raw_transaction', 'rawTransaction', 'rawTransactionHex']:
            if hasattr(signed_tx, attr):
                value = getattr(signed_tx, attr)
                if isinstance(value, bytes):
                    return value
                elif isinstance(value, str) and value.startswith('0x'):
                    return bytes.fromhex(value[2:])
                return value
        
        # Fallback: try to access transaction and encode
        if hasattr(signed_tx, 'transaction'):
            import rlp
            return rlp.encode(signed_tx.transaction)
        
        # Last resort: try to convert to bytes
        try:
            return bytes(signed_tx)
        except:
            raise ValueError(f"Cannot extract rawTransaction from {type(signed_tx)}, attributes: {[x for x in dir(signed_tx) if not x.startswith('_')]}")
    
    def register_task(self, task_hash: bytes, stake_amount: int) -> int:
        """Register a new AI task"""
        account = self._get_account()
        
        # Get current task count before registration (fallback method)
        try:
            task_count_before = self.registry.functions.taskCount().call()
        except:
            task_count_before = 0
        
        tx = self.registry.functions.registerTask(task_hash).build_transaction({
            "from": account.address,
            "value": stake_amount,
            "nonce": self.w3.eth.get_transaction_count(account.address),
            "gas": 200000,
            "gasPrice": self.w3.eth.gas_price
        })
        
        signed_tx = account.sign_transaction(tx)
        raw_tx = self._get_raw_transaction(signed_tx)
        tx_hash = self.w3.eth.send_raw_transaction(raw_tx)
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        
        # Try to process events first
        try:
            events = self.registry.events.TaskRegistered().process_receipt(receipt)
            if events and len(events) > 0:
                return events[0].args.taskId
        except Exception as e:
            pass
        
        # Fallback: get task count after registration
        try:
            task_count_after = self.registry.functions.taskCount().call()
            if task_count_after > task_count_before:
                return task_count_after - 1
        except:
            pass
        
        # Last resort: try to find task by hash in recent tasks
        try:
            for i in range(max(0, task_count_before), task_count_before + 10):
                try:
                    task = self.registry.functions.tasks(i).call()
                    if len(task) > 0 and task[0] == task_hash:
                        return i
                except:
                    continue
        except:
            pass
        
        # If all else fails, return task_count_before (should be the new task ID)
        return task_count_before
    
    def submit_result(self, task_id: int, result_hash: bytes) -> str:
        """Submit a result for a task"""
        account = self._get_account()
        
        # Pre-flight check: verify task status
        try:
            task = self.get_task(task_id)
            if task['status'] != 0:  # Registered = 0
                raise Exception(f"任务状态不正确: {task['status']} (需要: 0=Registered)")
        except Exception as e:
            print(f"⚠️ 任务检查失败: {e}")
        
        # Estimate gas first
        try:
            gas_estimate = self.registry.functions.submitResult(task_id, result_hash).estimate_gas({'from': account.address})
            gas_limit = int(gas_estimate * 1.2)  # 增加20%的缓冲
            print(f"📊 Gas估算: {gas_estimate}, 使用限制: {gas_limit}")
        except Exception as e:
            # 如果估算失败，使用默认值
            gas_limit = 200000
            print(f"⚠️  Gas估算失败，使用默认值: {gas_limit}")
            # 尝试从错误中获取信息
            error_str = str(e)
            if "Task not in Registered status" in error_str:
                raise Exception(f"❌ 任务状态不正确！任务 #{task_id} 的状态不是 Registered。当前状态: {task.get('status', 'N/A')} (0=Registered, 1=Executed, 2=Challenged, 3=Settled)")
            elif "Invalid result hash" in error_str:
                raise Exception(f"❌ 结果哈希无效！")
            else:
                raise Exception(f"❌ 交易预检查失败: {error_str}")
        
        tx = self.registry.functions.submitResult(task_id, result_hash).build_transaction({
            "from": account.address,
            "nonce": self.w3.eth.get_transaction_count(account.address),
            "gas": gas_limit,
            "gasPrice": self.w3.eth.gas_price
        })
        
        signed_tx = account.sign_transaction(tx)
        raw_tx = self._get_raw_transaction(signed_tx)
        tx_hash = self.w3.eth.send_raw_transaction(raw_tx)
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        
        # Check if transaction succeeded
        if receipt.status != 1:
            error_msg = f"❌ 提交结果交易失败: {tx_hash.hex()}\n"
            error_msg += f"Gas使用: {receipt.get('gasUsed', 'N/A')} / {tx.get('gas', 'N/A')}\n"
            
            # Try to get revert reason by simulating the call
            try:
                self.registry.functions.submitResult(task_id, result_hash).call({'from': account.address})
            except Exception as e:
                error_str = str(e)
                if "Task not in Registered status" in error_str:
                    error_msg += f"❌ 任务状态不正确！\n"
                    error_msg += f"   任务 #{task_id} 的状态不是 Registered。\n"
                    error_msg += f"   当前状态: {task.get('status', 'N/A')} (0=Registered, 1=Executed, 2=Challenged, 3=Settled)\n"
                    error_msg += f"   可能原因：任务已经被提交过结果，或者状态已被修改。\n"
                elif "Invalid result hash" in error_str:
                    error_msg += f"❌ 结果哈希无效！\n"
                elif "Invalid task ID" in error_str:
                    error_msg += f"❌ 任务ID无效！任务 #{task_id} 不存在。\n"
                else:
                    error_msg += f"错误原因: {error_str}\n"
            
            raise Exception(error_msg)
        
        return tx_hash.hex()
    
    def challenge_result(self, task_id: int, claimed_result_hash: bytes, stake_amount_eth: float = 0.1) -> int:
        """Challenge a submitted result
        
        Args:
            task_id: The ID of the task
            claimed_result_hash: The result hash claimed by challenger
            stake_amount_eth: Stake amount in ETH (default: 0.1 ETH, must match CHALLENGER_STAKE)
        """
        account = self._get_account()
        
        # Convert stake amount to wei
        stake_wei = self.w3.to_wei(stake_amount_eth, 'ether')
        
        # Pre-flight checks
        try:
            task = self.get_task(task_id)
            print(f"📋 任务状态检查: {task['status']} (需要: Executed)")
            if task['status'] != 1:  # Executed = 1
                raise Exception(f"任务状态不正确: {task['status']} (需要: 1=Executed)")
        except Exception as e:
            print(f"⚠️ 任务检查失败: {e}")
        
        # Pre-flight checks: verify conditions before creating challenge
        # Note: Some web3.py versions don't support value parameter in estimate_gas/call
        # So we check conditions separately without using value parameter
        
        # Check task status (already done above)
        
        # Check if there are enough jurors
        try:
            juror_count = self.judge.functions.jurorPool().call()
            if len(juror_count) < 3:
                raise Exception(
                    f"❌ 陪审团数量不足！\n"
                    f"   需要至少3个陪审团才能创建挑战。\n"
                    f"   当前陪审团数量: {len(juror_count)}\n"
                    f"   请运行: python3 register_jurors.py"
                )
        except Exception as e:
            error_str = str(e)
            if "陪审团数量不足" in error_str:
                raise
            # If we can't check jurors, we'll let the transaction fail and catch the error
        
        # Check if result hash matches (challenger must provide different result)
        try:
            task = self.get_task(task_id)
            submitted_result_hash = task.get('resultHash')
            if submitted_result_hash:
                # Convert hex string to bytes for comparison
                if isinstance(submitted_result_hash, str):
                    if submitted_result_hash.startswith('0x'):
                        submitted_bytes = bytes.fromhex(submitted_result_hash[2:])
                    else:
                        submitted_bytes = bytes.fromhex(submitted_result_hash)
                else:
                    submitted_bytes = submitted_result_hash
                
                if claimed_result_hash == submitted_bytes:
                    raise Exception(
                        f"❌ 结果哈希匹配！\n"
                        f"   挑战者的结果哈希必须与链上已提交的不同。\n"
                        f"   请运行AI分析获取不同的结果。"
                    )
        except Exception as e:
            error_str = str(e)
            if "结果哈希匹配" in error_str:
                raise
            # If check fails, continue (will be caught by transaction)
        
        # Check stake amount - now supports dynamic range
        if stake_amount_eth < 0.05 or stake_amount_eth > 0.15:
            raise Exception(
                f"❌ 挑战者质押金额超出有效范围！\n"
                f"   有效范围: 0.05 ETH - 0.15 ETH\n"
                f"   当前质押金额: {stake_amount_eth} ETH"
            )
        
        # Get challenge count before creating challenge
        challenge_count_before = self.judge.functions.challengeCount().call()
        
        tx = self.judge.functions.challengeResult(task_id, claimed_result_hash).build_transaction({
            "from": account.address,
            "nonce": self.w3.eth.get_transaction_count(account.address),
            "value": stake_wei,  # 添加质押金额
            "gas": 500000,  # Increased gas limit for juror selection
            "gasPrice": self.w3.eth.gas_price
        })
        
        signed_tx = account.sign_transaction(tx)
        raw_tx = self._get_raw_transaction(signed_tx)
        tx_hash = self.w3.eth.send_raw_transaction(raw_tx)
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        
        # Check if transaction succeeded
        if receipt.status != 1:
            error_msg = f"❌ 挑战交易失败: {tx_hash.hex()}\n"
            error_msg += f"Gas使用: {receipt.get('gasUsed', 'N/A')} / {tx.get('gas', 'N/A')}\n"
            
            # Try to get revert reason by estimating gas (call() doesn't support value parameter)
            try:
                self.judge.functions.challengeResult(task_id, claimed_result_hash).estimate_gas({
                    'from': account.address,
                    'value': stake_wei
                })
            except Exception as e:
                error_str = str(e)
                if "Challenger stake out of valid range" in error_str:
                    error_msg += f"❌ 挑战者质押金额超出有效范围！\n"
                    error_msg += f"   有效范围: 0.05 ETH - 0.15 ETH\n"
                    error_msg += f"   当前质押金额: {stake_amount_eth} ETH\n"
                elif "Not enough jurors" in error_str:
                    error_msg += f"❌ 陪审团数量不足！\n"
                    error_msg += f"   需要至少3个陪审团才能创建挑战。\n"
                    error_msg += f"   请运行: python3 register_jurors.py\n"
                elif "Task not in Executed status" in error_str:
                    error_msg += f"❌ 任务状态不正确！\n"
                    error_msg += f"   任务 #{task_id} 的状态不是 Executed。\n"
                elif "Task not in Challenged status" in error_str:
                    error_msg += f"❌ 任务状态不是Challenged！\n"
                    error_msg += f"   在转移资金前必须将任务状态更新为Challenged。\n"
                elif "Result hash matches" in error_str:
                    error_msg += f"❌ 结果哈希匹配！\n"
                    error_msg += f"   挑战者的结果哈希必须与链上已提交的不同。\n"
                elif "execution reverted" in error_str.lower():
                    error_msg += f"❌ 合约执行失败！\n"
                    error_msg += f"   合约在执行过程中遇到了错误并回滚。\n"
                    error_msg += f"   详细错误: {error_str}\n"
                else:
                    error_msg += f"错误原因: {error_str}\n"
            
            # Check task status and result hash
            try:
                task = self.get_task(task_id)
                error_msg += f"\n任务详情:\n"
                error_msg += f"  状态: {task['status']} (0=Registered, 1=Executed, 2=Challenged, 3=Settled)\n"
                
                task_result_hash = task.get('resultHash')
                if task_result_hash:
                    # Convert to bytes for comparison
                    if isinstance(task_result_hash, str):
                        if task_result_hash.startswith('0x'):
                            task_result_hash_bytes = bytes.fromhex(task_result_hash[2:])
                        else:
                            task_result_hash_bytes = bytes.fromhex(task_result_hash)
                    else:
                        task_result_hash_bytes = task_result_hash
                    
                    error_msg += f"  链上结果哈希: {task_result_hash}\n"
                    error_msg += f"  挑战者声称结果哈希: {claimed_result_hash.hex()}\n"
                    
                    # Check if hashes match
                    if task_result_hash_bytes == claimed_result_hash:
                        error_msg += f"  ⚠️  两个哈希相同！这就是失败的原因。\n"
                        error_msg += f"  解决方案: 挑战者必须声称一个不同的结果哈希。\n"
                    else:
                        error_msg += f"  ✓ 哈希不同，应该可以创建挑战\n"
                else:
                    error_msg += f"  链上结果哈希: None (任务可能未提交结果)\n"
            except Exception as e:
                error_msg += f"\n无法获取任务信息: {e}\n"
                import traceback
                error_msg += f"详细错误: {traceback.format_exc()}\n"
            
            # Check juror count
            try:
                # Try to count jurors by accessing jurorPool array
                juror_count = 0
                i = 0
                while i < 20:  # Check up to 20 jurors
                    try:
                        juror = self.judge.functions.jurorPool(i).call()
                        if juror == "0x0000000000000000000000000000000000000000":
                            break
                        juror_count += 1
                        i += 1
                    except:
                        break
                error_msg += f"\n陪审团数量: {juror_count} (需要至少3个)\n"
                if juror_count < 3:
                    error_msg += f"  ⚠️  陪审团数量不足！请运行: python3 register_jurors.py\n"
            except Exception as e:
                error_msg += f"\n无法检查陪审团数量: {e}\n"
            
            raise Exception(error_msg)
        
        # Process events
        try:
            events = self.judge.events.ChallengeCreated().process_receipt(receipt)
            if events and len(events) > 0:
                challenge_id = events[0].args.challengeId
                print(f"✓ ChallengeCreated事件解析成功: Challenge ID = {challenge_id}")
                return challenge_id
        except Exception as e:
            print(f"⚠ Warning: 事件解析失败: {e}")
        
        # Fallback: get challenge ID from challengeCount
        challenge_count_after = self.judge.functions.challengeCount().call()
        if challenge_count_after > challenge_count_before:
            challenge_id = challenge_count_after - 1
            print(f"✓ 使用fallback机制: Challenge ID = {challenge_id} (从challengeCount推断)")
            return challenge_id
        else:
            raise Exception("挑战创建失败: challengeCount未增加")
    
    def get_task(self, task_id: int) -> Dict[str, Any]:
        """Get task details"""
        task = self.registry.functions.getTask(task_id).call()
        return {
            "taskHash": task[0].hex(),
            "submitter": task[1],
            "stakeAmount": task[2],
            "status": task[3],
            "createdAt": task[4],
            "resultHash": task[5].hex() if task[5] != b'\x00' * 32 else None,
            "resultSubmitter": task[6],
            "resultSubmittedAt": task[7] if len(task) > 7 else 0
        }
    
    def refund_stake_if_no_challenge(self, task_id: int) -> str:
        """Refund stake if challenge period has passed without challenge
        
        Args:
            task_id: The ID of the task
            
        Returns:
            Transaction hash
        """
        account = self._get_account()
        
        tx = self.registry.functions.refundStakeIfNoChallenge(task_id).build_transaction({
            "from": account.address,
            "nonce": self.w3.eth.get_transaction_count(account.address),
            "gas": 100000,
            "gasPrice": self.w3.eth.gas_price
        })
        
        signed_tx = account.sign_transaction(tx)
        raw_tx = self._get_raw_transaction(signed_tx)
        tx_hash = self.w3.eth.send_raw_transaction(raw_tx)
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        
        if receipt.status != 1:
            raise Exception(f"退回质押金交易失败: {tx_hash.hex()}")
        
        return tx_hash.hex()
    
    def register_as_juror(self, stake_amount: int) -> str:
        """Register as a potential juror"""
        account = self._get_account()
        
        tx = self.judge.functions.registerAsJuror().build_transaction({
            "from": account.address,
            "value": stake_amount,
            "nonce": self.w3.eth.get_transaction_count(account.address),
            "gas": 100000,
            "gasPrice": self.w3.eth.gas_price
        })
        
        signed_tx = account.sign_transaction(tx)
        raw_tx = self._get_raw_transaction(signed_tx)
        tx_hash = self.w3.eth.send_raw_transaction(raw_tx)
        self.w3.eth.wait_for_transaction_receipt(tx_hash)

        return tx_hash.hex()

    def settle_challenge(self, challenge_id, private_key=None):
        """
        结算挑战
        
        Args:
            challenge_id (int): 挑战ID
            private_key (str, optional): 私钥，如果不提供则使用实例的账户
            
        Returns:
            str: 交易哈希
        """
        # 如果提供了私钥，则使用它创建账户；否则使用实例中的账户
        if private_key:
            account = self.w3.eth.account.from_key(private_key)
        elif self.account:
            account = self.account
        else:
            raise ValueError("需要提供私钥或在初始化时设置私钥")
        
        # 检查合约余额
        contract_balance = self.w3.eth.get_balance(self.judge_address)
        print(f"[DEBUG] 合约地址 {self.judge_address} 余额: {self.w3.from_wei(contract_balance, 'ether')} ETH")
        
        # 构造交易
        nonce = self.w3.eth.get_transaction_count(account.address)
        gas_price = self.w3.eth.gas_price
        
        tx = {
            'from': account.address,
            'to': self.judge_address,
            'nonce': nonce,
            'gasPrice': gas_price,
            'gas': 500000,  # 增加gas限制
            'data': self.judge.functions.settleChallenge(challenge_id).build_transaction({
                'nonce': nonce,
                'gasPrice': gas_price,
                'gas': 500000
            })['data']
        }
        
        print(f"[DEBUG] 交易详情: From={account.address}, To={self.judge_address}")
        
        # 签名并发送交易
        signed_tx = account.sign_transaction(tx)
        raw_tx = self._get_raw_transaction(signed_tx)
        tx_hash = self.w3.eth.send_raw_transaction(raw_tx)
        print(f"[DEBUG] 交易已发送，哈希: {tx_hash.hex()}")
        
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        print(f"[DEBUG] 交易收据状态: {receipt.status}")
        
        if receipt.status != 1:
            # Try to get more details about the failure
            try:
                # Try to call the function to see the revert reason
                print(f"[DEBUG] 尝试调用函数以获取更多错误信息...")
                self.judge.functions.settleChallenge(challenge_id).call({
                    'from': account.address,
                    'gas': 500000
                })
            except Exception as call_error:
                print(f"[DEBUG] 调用函数失败: {str(call_error)}")
                raise Exception(f"结算交易失败，交易哈希: {tx_hash.hex()}, 原因: {str(call_error)}")
            raise Exception(f"结算交易失败，交易哈希: {tx_hash.hex()}")

        return tx_hash.hex()

