"""
挑战处理器
处理挑战相关的操作，如投票等
"""

from web3 import Web3
from eth_account import Account


class ChallengeHandler:
    """Handler for challenge-related operations"""
    
    def __init__(self, client, agent_runner):
        """
        Initialize challenge handler
        
        Args:
            client: VACPClient instance
            agent_runner: AgentRunner instance
        """
        self.client = client
        self.agent_runner = agent_runner
    
    def vote_as_juror(self, challenge_id: int, task_id: int, input_text: str, 
                      manual_result=None, node_id=None):
        """
        Vote as a juror on a challenge
        
        Args:
            challenge_id: Challenge ID
            task_id: Task ID
            input_text: Input text for the task
            manual_result: Manual judgment result (optional)
            node_id: Node ID for the agent runner (optional)
            
        Returns:
            Transaction hash
        """
        account = self.client._get_account()
        user_address = account.address
        
        try:
            # 获取挑战信息
            challenge_info = self.client.judge.functions.getChallenge(challenge_id).call()
            challenge_status = challenge_info[3]  # status is at index 3
            
            # 检查挑战状态
            if challenge_status != 1:  # 1 = Voting
                status_map = {0: "Pending", 1: "Voting", 2: "Settled"}
                status_text = status_map.get(challenge_status, f"Unknown({challenge_status})")
                raise Exception(f"挑战状态不正确: {status_text} (需要 Voting)。挑战可能已经结算或尚未开始投票。")
            
            # 检查用户是否是选中的陪审员
            jurors = self.client.judge.functions.getChallengeJurors(challenge_id).call()
            user_is_juror = user_address.lower() in [j.lower() for j in jurors]
            if not user_is_juror:
                error_msg = f"❌ 您不是该挑战的选中陪审团\n"
                error_msg += f"   您的地址: {user_address}\n"
                error_msg += f"   选中的陪审团:\n"
                for i, j in enumerate(jurors, 1):
                    error_msg += f"     {i}. {j}\n"
                raise Exception(error_msg.strip())
            
            # 检查投票数
            votes_for_challenger = challenge_info[4]
            votes_for_submitter = challenge_info[5]
            total_votes = votes_for_challenger + votes_for_submitter
            juror_count = challenge_info[6] if len(challenge_info) > 6 else len(jurors)
            
            # 检查当前用户是否已经投过票（通过尝试estimate_gas）
            try:
                test_vote = b'\x00' * 32
                self.client.judge.functions.submitJurorVote(
                    challenge_id, test_vote
                ).estimate_gas({'from': account.address})
                # 如果estimate_gas成功，说明可以投票（未投票）
            except Exception as vote_check:
                vote_check_str = str(vote_check)
                if "Already voted" in vote_check_str:
                    raise Exception(f"❌ 您已经投过票了！当前投票数: {total_votes}/{juror_count}")
                elif "Not a selected juror" in vote_check_str:
                    raise Exception(f"❌ 您不是该挑战的选中陪审团")
                elif "Challenge not in Voting status" in vote_check_str:
                    status_map = {0: "Pending", 1: "Voting", 2: "Settled"}
                    status_text = status_map.get(challenge_status, f"Unknown({challenge_status})")
                    raise Exception(f"❌ 挑战状态不正确: {status_text} (需要 Voting)")
                # 其他错误继续，让交易自己处理
            
        except Exception as e:
            # If it's already our custom error, re-raise it
            if "挑战状态不正确" in str(e) or "❌" in str(e) or "您已经投过票了" in str(e):
                raise
            # Otherwise, wrap it
            raise Exception(f"投票预检查失败: {str(e)}")
        
        # Get challenge info to compare claimed result hash
        claimed_result_hash = challenge_info[2] if len(challenge_info) > 2 else None
        
        # 使用手动判断结果或运行AI（优先使用手动判断）
        if manual_result:
            # 使用用户提供的手动判断结果
            result = manual_result
            result_hash = self.agent_runner.compute_result_hash(result)
        else:
            # 如果没有提供手动判断，使用AI（兼容旧代码）
            if node_id:
                result = self.agent_runner.run(input_text, node_id=node_id)
            else:
                result = self.agent_runner.run(input_text, node_id=f"juror_{user_address}")
            result_hash = self.agent_runner.compute_result_hash(result)
        
        # Get submitted result hash from task
        task = self.client.get_task(task_id)
        submitted_hash_str = task.get('resultHash')
        submitted_hash_bytes = None
        if submitted_hash_str:
            submitted_hash_bytes = bytes.fromhex(submitted_hash_str[2:]) if submitted_hash_str.startswith('0x') else bytes.fromhex(submitted_hash_str)
        
        # Convert claimed result hash (challenger's claim)
        claimed_hash_bytes = None
        if claimed_result_hash is not None:
            if isinstance(claimed_result_hash, bytes):
                claimed_hash_bytes = claimed_result_hash
            elif isinstance(claimed_result_hash, str):
                claimed_hash_bytes = bytes.fromhex(claimed_result_hash[2:]) if claimed_result_hash.startswith('0x') else bytes.fromhex(claimed_result_hash)
        
        # 投票判断逻辑：
        # 1. 如果陪审团的验证结果与挑战者声称的一致 → 支持挑战者
        # 2. 如果陪审团的验证结果与链上已提交的一致 → 支持提交者
        # 3. 如果陪审团的验证结果与两者都不同 → 默认支持挑战者（挑战者质疑链上结果）
        challenger_correct = False
        
        if claimed_hash_bytes and result_hash == claimed_hash_bytes:
            # 情况1: 陪审团的验证结果与挑战者声称的一致 → 支持挑战者
            challenger_correct = True
        elif submitted_hash_bytes and result_hash == submitted_hash_bytes:
            # 情况2: 陪审团的验证结果与链上已提交的一致 → 支持提交者
            challenger_correct = False
        else:
            # 情况3: 陪审团的验证结果与两者都不同 → 默认支持挑战者
            challenger_correct = True
        
        # Prepare vote hash
        # 非零哈希表示支持挑战者，零哈希表示支持提交者
        vote_hash = result_hash if challenger_correct else b'\x00' * 32
        
        # Submit vote transaction
        tx = self.client.judge.functions.submitJurorVote(challenge_id, vote_hash).build_transaction({
            "from": account.address,
            "nonce": self.client.w3.eth.get_transaction_count(account.address),
            "gas": 200000,
            "gasPrice": self.client.w3.eth.gas_price
        })
        
        signed_tx = account.sign_transaction(tx)
        raw_tx = self.client._get_raw_transaction(signed_tx)
        tx_hash = self.client.w3.eth.send_raw_transaction(raw_tx)
        receipt = self.client.w3.eth.wait_for_transaction_receipt(tx_hash)
        
        if receipt.status != 1:
            # 交易失败，获取详细信息
            error_msg = f"❌ 投票交易失败: {tx_hash.hex()}\n"
            error_msg += f"Gas使用: {receipt.gasUsed} / {tx['gas']}\n"
            
            # 检查挑战状态和每个陪审团的投票状态
            try:
                challenge_info_after = self.client.judge.functions.getChallenge(challenge_id).call()
                status_after = challenge_info_after[3]
                votes_after = challenge_info_after[4] + challenge_info_after[5]
                juror_count_after = challenge_info_after[6] if len(challenge_info_after) > 6 else len(jurors)
                
                status_map = {0: "Pending", 1: "Voting", 2: "Settled"}
                status_text_after = status_map.get(status_after, f"Unknown({status_after})")
                error_msg += f"\n挑战当前状态: {status_text_after}\n"
                error_msg += f"当前投票数: {votes_after}/{juror_count_after}\n"
                
                # 检查每个陪审团的投票状态
                error_msg += "\n陪审团投票状态检查:\n"
                for i, juror_addr in enumerate(jurors, 1):
                    try:
                        # 尝试检查该陪审团是否已投票
                        test_vote_check = b'\x01' * 32  # Different test hash
                        self.client.judge.functions.submitJurorVote(
                            challenge_id, test_vote_check
                        ).estimate_gas({'from': juror_addr})
                        # 如果成功，说明该陪审团未投票
                        error_msg += f"  {i}. {juror_addr[:10]}... (未投票)\n"
                    except Exception as juror_check:
                        juror_check_str = str(juror_check)
                        if "Already voted" in juror_check_str:
                            error_msg += f"  {i}. {juror_addr[:10]}... (已投票)\n"
                        else:
                            error_msg += f"  {i}. {juror_addr[:10]}... (状态未知)\n"
                            
            except Exception as status_check_error:
                error_msg += f"\n无法获取详细状态信息: {status_check_error}"
            
            raise Exception(error_msg)
        
        return tx_hash.hex()
