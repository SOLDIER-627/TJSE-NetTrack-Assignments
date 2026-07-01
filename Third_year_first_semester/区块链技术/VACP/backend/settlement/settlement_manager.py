"""
挑战结算管理器
负责处理挑战结算逻辑和声誉系统
"""

import json
import os
import time
from pathlib import Path
from web3 import Web3
from agentkit import VACPClient


class SettlementManager:
    def __init__(self, rpc_url, registry_address, judge_address, data_dir):
        self.rpc_url = rpc_url
        self.registry_address = registry_address
        self.judge_address = judge_address
        self.data_dir = Path(data_dir)
        
        # 确保数据目录存在
        self.data_dir.mkdir(exist_ok=True)
        
        # 声誉数据文件
        self.reputations_file = self.data_dir / 'reputations.json'
        # 结算记录文件
        self.settlements_file = self.data_dir / 'settlements.json'
        # 陪审员投票记录文件
        self.juror_votes_file = self.data_dir / 'juror_votes.json'
        
        # 加载数据
        self.reputations = self._load_reputations()
        self.settlements = self._load_settlements()
        self.juror_votes = self._load_juror_votes()
    
    def _load_reputations(self):
        """加载声誉数据"""
        if self.reputations_file.exists():
            try:
                with open(self.reputations_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"[WARNING] 加载声誉数据失败: {e}")
                return {}
        return {}
    
    def _load_settlements(self):
        """加载结算记录"""
        if self.settlements_file.exists():
            try:
                with open(self.settlements_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # 将字符串键转换为整数键
                    return {int(k): v for k, v in data.items()}
            except Exception as e:
                print(f"[WARNING] 加载结算记录失败: {e}")
                return {}
        return {}
    
    def _load_juror_votes(self):
        """加载陪审员投票记录"""
        if self.juror_votes_file.exists():
            try:
                with open(self.juror_votes_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # 将字符串键转换为整数键
                    return {int(k): v for k, v in data.items()}
            except Exception as e:
                print(f"[WARNING] 加载陪审员投票记录失败: {e}")
                return {}
        return {}
    
    def _save_reputations(self):
        """保存声誉数据"""
        try:
            with open(self.reputations_file, 'w', encoding='utf-8') as f:
                json.dump(self.reputations, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"[ERROR] 保存声誉数据失败: {e}")
            return False
    
    def _save_settlements(self):
        """保存结算记录"""
        try:
            with open(self.settlements_file, 'w', encoding='utf-8') as f:
                json.dump(self.settlements, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"[ERROR] 保存结算记录失败: {e}")
            return False
    
    def _save_juror_votes(self):
        """保存陪审员投票记录"""
        try:
            with open(self.juror_votes_file, 'w', encoding='utf-8') as f:
                json.dump(self.juror_votes, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"[ERROR] 保存陪审员投票记录失败: {e}")
            return False
    
    def record_juror_vote(self, challenge_id, juror_address, vote_hash):
        """记录陪审员投票"""
        try:
            # 初始化挑战ID的记录
            if challenge_id not in self.juror_votes:
                self.juror_votes[challenge_id] = {}
            
            # 记录陪审员投票
            self.juror_votes[challenge_id][juror_address.lower()] = {
                'vote_hash': vote_hash.hex(),
                'timestamp': int(time.time())
            }
            
            # 保存到文件
            return self._save_juror_votes()
        except Exception as e:
            print(f"[ERROR] 记录陪审员投票失败: {e}")
            return False
    
    def get_juror_vote(self, challenge_id, juror_address):
        """获取陪审员投票记录"""
        try:
            if challenge_id in self.juror_votes and juror_address.lower() in self.juror_votes[challenge_id]:
                return self.juror_votes[challenge_id][juror_address.lower()]
            return None
        except Exception as e:
            print(f"[ERROR] 获取陪审员投票记录失败: {e}")
            return None
    
    def get_user_client(self, private_key):
        """获取用户的VACP客户端"""
        try:
            return VACPClient(
                self.rpc_url,
                self.registry_address,
                self.judge_address,
                private_key
            )
        except Exception as e:
            raise Exception(f"无法初始化VACP客户端: {str(e)}")

    def settle_challenge(self, challenge_id, user_private_key):
        """
        结算挑战
        
        Args:
            challenge_id (int): 挑战ID
            user_private_key (str): 用户私钥
            
        Returns:
            dict: 结算结果
        """
        try:
            # 获取用户客户端
            client = self.get_user_client(user_private_key)
            w3 = Web3(Web3.HTTPProvider(self.rpc_url))
            judge_contract = w3.eth.contract(
                address=Web3.to_checksum_address(self.judge_address),
                abi=client._load_judge_abi()
            )
            
            # 获取合约余额以供后续使用
            contract_balance = w3.eth.get_balance(Web3.to_checksum_address(self.judge_address))
            print(f"[DEBUG] 合约地址 {self.judge_address} 余额: {w3.from_wei(contract_balance, 'ether')} ETH")
            
            # 首先检查挑战计数
            challenge_count = judge_contract.functions.challengeCount().call()
            print(f"[DEBUG] 当前挑战计数: {challenge_count}, 请求的挑战ID: {challenge_id}")
            
            if challenge_id >= challenge_count:
                return {
                    'success': False,
                    'error': f'无效的挑战ID！当前最大挑战ID为 {challenge_count - 1}，请求的ID为 {challenge_id}'
                }
            
            # 获取挑战详细信息 - 使用 getChallengeDetailed 而不是 getChallenge
            challenge = judge_contract.functions.getChallengeDetailed(challenge_id).call()
            
            # 1. 验证挑战状态（更准确的检查）
            status = challenge[3]  # 挑战状态
            
            print(f"[DEBUG] 挑战 #{challenge_id} 状态: {status}")
            
            if status == 2:  # 已经结算
                return {
                    'success': False,
                    'error': f'挑战 #{challenge_id} 已结算，无需重复结算'
                }
            
            # 2. 检查是否所有陪审团都已投票
            jurors = judge_contract.functions.getChallengeJurors(challenge_id).call()
            votes_for_challenger = challenge[4]
            votes_for_submitter = challenge[5]
            total_votes = votes_for_challenger + votes_for_submitter
            
            print(f"[DEBUG] 挑战 #{challenge_id} 陪审员数量: {len(jurors)}, 总投票数: {total_votes}")
            print(f"[DEBUG] 挑战者投票: {votes_for_challenger}, 提交者投票: {votes_for_submitter}")
            
            # 检查陪审团数量是否正确（应该是3个）
            if len(jurors) != 3:
                return {
                    'success': False,
                    'error': f'挑战 #{challenge_id} 陪审团数量不正确 ({len(jurors)}/3)'
                }
            
            # 检查投票是否完成（3个陪审团都应该投票）
            if total_votes != 3:  # 必须正好3票（所有陪审团都投票）
                return {
                    'success': False,
                    'error': f'挑战 #{challenge_id} 投票未完成 ({total_votes}/3)'
                }
            
            # 解析挑战信息
            task_id = challenge[0]
            challenger = challenge[1]
            submitter = challenge[2]
            status = challenge[3]
            votes_for_challenger = challenge[4]
            votes_for_submitter = challenge[5]
            challenger_stake = challenge[6]
            task_stake_amount = challenge[7]  # 从挑战中获取任务质押金额
            
            print(f"[DEBUG] 从挑战信息获取的任务质押金额: {w3.from_wei(task_stake_amount, 'ether')} ETH")
            
            # 如果挑战中保存的质押金额为0，尝试从Registry获取
            if task_stake_amount == 0:
                # 估算任务质押金额
                registry_contract = w3.eth.contract(
                    address=Web3.to_checksum_address(self.registry_address),
                    abi=client._load_registry_abi()
                )
                task = registry_contract.functions.getTask(task_id).call()
                
                print(f"[DEBUG] 任务 #{task_id} 状态: {task[3]}, 质押金额: {w3.from_wei(task[2], 'ether')} ETH")
                
                # ============ 修正：质押金额在索引2 ============
                registry_task_stake = task[2]  # stakeAmount字段在索引2
                print(f"[DEBUG] Registry中的任务 #{task_id} 质押金额: {w3.from_wei(registry_task_stake, 'ether')} ETH")
                
                # ============ 详细的调试信息 ============
                print(f"[DEBUG] 完整的任务数据结构:")
                print(f"  task[0] (taskHash): {task[0].hex()}")
                print(f"  task[1] (submitter): {task[1]}")
                print(f"  task[2] (stakeAmount): {task[2]} wei")
                print(f"  task[3] (status): {task[3]}")
                result_hash_display = task[5].hex() if task[5] != bytes(32) else None
                print(f"  task[5] (resultHash): {result_hash_display}")
                print(f"  task[6] (resultSubmitter): {task[6]}")
                if len(task) > 7:
                    print(f"  task[7] (resultSubmittedAt): {task[7]}")
                # =========================================
                
                # 使用Registry中的质押金额
                if registry_task_stake > 0:
                    task_stake_amount = registry_task_stake
                    print(f"[DEBUG] 使用Registry中的任务质押金额: {w3.from_wei(task_stake_amount, 'ether')} ETH")
                else:
                    # 如果还是0，使用默认值1 ETH
                    print(f"[WARNING] 任务质押金额为0，使用默认值 1 ETH")
                    task_stake_amount = Web3.to_wei(1.0, 'ether')
            
            # 确定赢家
            challenger_won = votes_for_challenger > votes_for_submitter
            
            # ============ 修正：根据挑战信息计算奖励 ============
            # 挑战者获胜时：挑战者获得质押金额的70% + 返还挑战者质押
            # 挑战者失败时：挑战者质押被罚没，提交者和陪审团分配
            
            # 挑战者质押金额（已从挑战信息中获取）
            print(f"[DEBUG] 挑战者质押金额: {w3.from_wei(challenger_stake, 'ether')} ETH")
            
            if challenger_won:
                # 挑战者获胜：获得任务质押金额的70% + 返还挑战者质押
                # 修改为正确的分配方式：
                # 1. 任务质押金1 ETH作为奖励池
                # 2. 挑战者获得：0.1 ETH (自身质押返还) + 0.7 ETH (奖励)
                # 3. 每个陪审员获得：0.1 ETH (奖励)
                task_reward_pool = task_stake_amount  # 1 ETH 奖励池
                challenger_reward = (task_reward_pool * 70) // 100  # 0.7 ETH
                juror_reward_per_juror = (task_reward_pool * 10) // 100  # 0.1 ETH 每人
                
                # 总转账金额 = 返还挑战者质押 + 挑战者奖励 + 陪审员奖励
                # 注意：任务质押金将从Registry合约转移到Judge合约，所以需要加上合约当前余额
                total_transfer_amount = challenger_stake + challenger_reward + juror_reward_per_juror * 3
                
                print(f"[DEBUG] 挑战者获胜时计算:")
                print(f"  任务质押金: {w3.from_wei(task_reward_pool, 'ether')} ETH")
                print(f"  挑战者质押返还: {w3.from_wei(challenger_stake, 'ether')} ETH")
                print(f"  挑战者奖励 (70%): {w3.from_wei(challenger_reward, 'ether')} ETH")
                print(f"  每个陪审员奖励 (10%): {w3.from_wei(juror_reward_per_juror, 'ether')} ETH")
                print(f"  合约当前余额: {w3.from_wei(contract_balance, 'ether')} ETH")
                print(f"  需要额外资金: {w3.from_wei(task_reward_pool, 'ether')} ETH (任务质押金)")
            else:
                # 挑战者失败：挑战者质押被罚没，提交者获得50%，陪审团获得50%
                challenger_penalty = challenger_stake
                submitter_reward = (challenger_penalty * 50) // 100
                juror_reward_per_juror = (challenger_penalty * 50) // 100 // 3
                
                # 总转账金额 = 提交者奖励 + 陪审员奖励
                total_transfer_amount = submitter_reward + juror_reward_per_juror * 3
                
                print(f"[DEBUG] 提交者获胜时计算:")
                print(f"  挑战者罚没: {w3.from_wei(challenger_penalty, 'ether')} ETH")
                print(f"  提交者奖励 (50%): {w3.from_wei(submitter_reward, 'ether')} ETH")
                print(f"  每个陪审员奖励 (16.67%): {w3.from_wei(juror_reward_per_juror, 'ether')} ETH")
            
            print(f"[DEBUG] 预计转账总额: {w3.from_wei(total_transfer_amount, 'ether')} ETH")
            print(f"[DEBUG] 合约余额 vs 预计转账: {w3.from_wei(contract_balance, 'ether')} ETH vs {w3.from_wei(total_transfer_amount, 'ether')} ETH")
            
            if contract_balance < total_transfer_amount:
                error_msg = (f"合约余额不足，无法完成结算。\n"
                           f"需要 {w3.from_wei(total_transfer_amount, 'ether')} ETH，当前仅有 {w3.from_wei(contract_balance, 'ether')} ETH\n"
                           f"请向合约地址 {self.judge_address} 转入至少 {w3.from_wei(total_transfer_amount - contract_balance, 'ether')} ETH 后重试。")
                return {
                    'success': False,
                    'error': error_msg
                }
            
            # 3. 调用智能合约的settleChallenge方法
            print(f"[DEBUG] 开始调用settle_challenge，挑战ID: {challenge_id}")
            tx_hash = client.settle_challenge(challenge_id, user_private_key)
            
            # 等待交易确认
            receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
            if receipt.status != 1:
                return {
                    'success': False,
                    'error': f'结算交易失败，交易哈希: {tx_hash}'
                }
            
            # 4. 记录详细的资金分配信息
            settlement_record = {
                'challenge_id': challenge_id,
                'task_id': task_id,
                'settled_at': w3.eth.get_block('latest')['timestamp'],
                'challenger_won': challenger_won,
                'challenger': challenger,
                'submitter': submitter,
                'votes_for_challenger': votes_for_challenger,
                'votes_for_submitter': votes_for_submitter,
                'jurors': jurors,
                'transactions': []  # 这里可以记录资金分配详情
            }
            
            self.settlements[challenge_id] = settlement_record
            self._save_settlements()
            
            # 5. 自动更新声誉
            self._update_reputations_after_settlement(challenge_id, challenge, jurors)
            
            return {
                'success': True,
                'tx_hash': tx_hash,
                'challenger_won': challenger_won,
                'message': f'挑战 #{challenge_id} 结算成功！'
            }
            
        except Exception as e:
            import traceback
            error_details = f"结算挑战时发生错误: {str(e)}"
            print(f"[ERROR] {error_details}")
            print(traceback.format_exc())
            return {
                'success': False,
                'error': error_details
            }
    
    def _update_reputations_after_settlement(self, challenge_id, challenge_info, jurors):
        """结算后自动更新所有相关节点的声誉"""
        try:
            # 解析挑战信息
            challenger = challenge_info[1]
            submitter = challenge_info[2]
            votes_for_challenger = challenge_info[4]
            votes_for_submitter = challenge_info[5]
            
            # 确定赢家
            challenger_won = votes_for_challenger > votes_for_submitter
            
            # 确定投票比例结果
            vote_ratio_result = None
            if challenger_won:
                # 挑战者获胜
                vote_ratio_result = "success"
            else:
                # 提交者获胜，根据投票比例确定失败类型
                if votes_for_challenger == 1 and votes_for_submitter == 2:
                    vote_ratio_result = "fail_2_1"
                elif votes_for_challenger == 0 and votes_for_submitter == 3:
                    vote_ratio_result = "fail_3_0"
                else:
                    vote_ratio_result = "fail_other"  # 其他失败情况
            
            # 更新挑战者和提交者
            if challenger_won:
                # 挑战者获胜
                self.update_reputation(challenger, challenge_id, vote_correct=True, vote_ratio="success")
                
                # 提交者可能提交了错误结果
                # 根据投票比例确定信誉扣分
                vote_ratio_for_submitter = None
                is_malicious = False
                if votes_for_submitter == 0:
                    # 完全错误，恶意提交
                    vote_ratio_for_submitter = "fail_3_0"
                    is_malicious = True
                elif votes_for_submitter == 1:
                    # 大部分错误
                    vote_ratio_for_submitter = "fail_2_1"
                else:
                    # 其他情况使用默认逻辑
                    vote_ratio_for_submitter = "fail_other"
                
                self.update_reputation(submitter, challenge_id, vote_correct=False, 
                                     is_malicious=is_malicious, vote_ratio=vote_ratio_for_submitter)
            else:
                # 提交者获胜
                self.update_reputation(submitter, challenge_id, vote_correct=True, vote_ratio=vote_ratio_result)
                
                # 挑战者可能恶意挑战
                # 根据投票比例确定信誉扣分
                vote_ratio_for_challenger = None
                is_malicious = False
                if votes_for_challenger == 0:
                    # 完全错误，恶意挑战
                    vote_ratio_for_challenger = "fail_3_0"
                    is_malicious = True
                elif votes_for_challenger == 1:
                    # 大部分错误
                    vote_ratio_for_challenger = "fail_2_1"
                else:
                    # 其他情况使用默认逻辑
                    vote_ratio_for_challenger = "fail_other"
                
                self.update_reputation(challenger, challenge_id, vote_correct=False, 
                                     is_malicious=is_malicious, vote_ratio=vote_ratio_for_challenger)
            
            # 更新陪审团声誉
            # 使用我们记录的投票信息来准确判断每个陪审员的投票是否正确
            for juror in jurors:
                # 排除挑战者和提交者（他们不是陪审员）
                if juror == challenger or juror == submitter:
                    continue
                
                try:
                    # 获取该陪审员的投票记录
                    juror_vote = self.get_juror_vote(challenge_id, juror)
                    
                    if juror_vote:
                        # 有记录的投票信息，准确判断投票是否正确
                        vote_hash = bytes.fromhex(juror_vote['vote_hash'])
                        
                        # 判断该陪审员投票是否正确
                        if challenger_won:
                            # 挑战者获胜，支持挑战者的投票是正确的
                            # 非零哈希表示支持挑战者
                            vote_correct = (vote_hash != b'\x00' * 32)
                        else:
                            # 提交者获胜，支持提交者的投票是正确的
                            # 零哈希表示支持提交者
                            vote_correct = (vote_hash == b'\x00' * 32)
                    else:
                        # 没有投票记录，使用简化逻辑
                        print(f"[INFO] 无陪审员 {juror} 的投票记录，使用简化逻辑")
                        vote_correct = True  # 假设投了获胜方
                    
                    # 陪审员的信誉更新使用与挑战者/提交者相同的投票比例
                    self.update_reputation(juror, challenge_id, vote_correct=vote_correct, vote_ratio=vote_ratio_result)
                    
                except Exception as e:
                    print(f"[WARNING] 处理陪审员 {juror} 声誉更新时出错: {e}")
                
        except Exception as e:
            print(f"[ERROR] 更新声誉时发生错误: {e}")
    
    def get_reputation(self, address):
        """
        获取指定地址的声誉信息
        
        Args:
            address (str): 节点地址
            
        Returns:
            dict: 声誉信息
        """
        address = address.lower()  # 统一使用小写地址
        
        if address in self.reputations:
            return {
                'success': True,
                'address': address,
                'reputation': self.reputations[address]
            }
        else:
            # 返回默认声誉信息
            default_reputation = {
                'score': 500,
                'totalVotes': 0,
                'correctVotes': 0,
                'maliciousActions': 0,
                'history': []
            }
            return {
                'success': True,
                'address': address,
                'reputation': default_reputation
            }
    
    def update_reputation(self, address, challenge_id, vote_correct, is_malicious=False, vote_ratio=None):
        """
        更新节点声誉
        
        Args:
            address (str): 节点地址
            challenge_id (int): 挑战ID
            vote_correct (bool): 投票是否正确
            is_malicious (bool): 是否有恶意行为
            vote_ratio (str): 投票比例结果 ("success", "fail_2_1", "fail_3_0")
            
        Returns:
            dict: 更新结果
        """
        address = address.lower()  # 统一使用小写地址
        
        # 如果地址不在声誉系统中，则初始化
        if address not in self.reputations:
            self.reputations[address] = {
                'score': 500,
                'totalVotes': 0,
                'correctVotes': 0,
                'maliciousActions': 0,
                'history': []
            }
        
        reputation = self.reputations[address]
        
        # 更新统计信息
        reputation['totalVotes'] += 1
        if vote_correct:
            reputation['correctVotes'] += 1
        
        # 根据博弈算法说明文档更新信誉分数
        if vote_ratio == "success":
            # 挑战成功: +15分
            reputation['score'] += 15
        elif vote_ratio == "fail_2_1":
            # 失败 2:1: -5分
            reputation['score'] -= 5
            reputation['score'] = max(0, reputation['score'])  # 最低为0分
        elif vote_ratio == "fail_3_0":
            # 失败 3:0: -15分
            reputation['score'] -= 15
            reputation['score'] = max(0, reputation['score'])  # 最低为0分
        else:
            # 默认的信誉更新逻辑（保持向后兼容）
            if vote_correct:
                # 投票正确增加10分
                reputation['score'] += 10
            else:
                # 投票错误扣5分
                reputation['score'] -= 5
                reputation['score'] = max(0, reputation['score'])  # 最低为0分
            
            if is_malicious:
                reputation['maliciousActions'] += 1
                # 恶意行为扣50分
                reputation['score'] -= 50
                reputation['score'] = max(0, reputation['score'])  # 最低为0分
        
        # 添加历史记录
        reputation['history'].append({
            'challenge_id': challenge_id,
            'vote_correct': vote_correct,
            'is_malicious': is_malicious,
            'vote_ratio': vote_ratio,
            'timestamp': Web3.to_hex(Web3.keccak(text=f"{address}{challenge_id}"))  # 简单的时间戳标识
        })
        
        # 保存声誉数据
        self._save_reputations()
        
        return {
            'success': True,
            'message': '声誉更新成功',
            'new_score': reputation['score']
        }