import React, { useState, useEffect } from 'react';
import './UserActions.css';
import api from '../api';
import ManualJudgment from './ManualJudgment';

function UserActions({ user, tasks, challenges, onTaskCreated, onResultSubmitted, onChallengeCreated, onVoteSubmitted, addEvent, onNavigateToChallenge }) {
  const [activeTab, setActiveTab] = useState('register');
  const [loading, setLoading] = useState(false);
  
  // 充值相关
  const [fundAmount, setFundAmount] = useState('10');
  const [funding, setFunding] = useState(false);
  
  // 注册节点表单
  const [nodeStake, setNodeStake] = useState('0.01');
  
  // 注册任务表单
  const [taskInput, setTaskInput] = useState('');
  // 质押金额由平台统一决定，用户无需设置
  
  // 提交结果相关
  const [submittableTasks, setSubmittableTasks] = useState([]);
  const [selectedTaskForResult, setSelectedTaskForResult] = useState(null);
  const [resultJudgment, setResultJudgment] = useState(null);
  
  // 创建挑战相关
  const [challengeableTasks, setChallengeableTasks] = useState([]);
  const [selectedTaskForChallenge, setSelectedTaskForChallenge] = useState(null);
  const [challengeJudgment, setChallengeJudgment] = useState(null);
  
  // 投票相关
  const [myJurorDuties, setMyJurorDuties] = useState([]);
  const [selectedChallengeForVote, setSelectedChallengeForVote] = useState(null);
  const [voteJudgment, setVoteJudgment] = useState(null);
  const [allTasks, setAllTasks] = useState([]); // 存储所有任务（用于投票时获取输入文本）

  // 加载可提交的任务列表
  useEffect(() => {
    if (activeTab === 'result') {
      loadSubmittableTasks();
    }
  }, [activeTab]);

  // 加载可挑战的任务列表
  useEffect(() => {
    if (activeTab === 'challenge') {
      loadChallengeableTasks();
    }
  }, [activeTab]);

  // 加载我的陪审团职责
  useEffect(() => {
    if (activeTab === 'vote') {
      loadMyJurorDuties();
      loadAllTasks(); // 加载所有任务以获取输入文本
    }
  }, [activeTab, challenges]);

  const loadAllTasks = async () => {
    try {
      console.log('🔄 正在加载所有任务...');
      const result = await api.getTasks();
      console.log('📋 所有任务API响应:', result);
      if (result.success) {
        const tasks = result.tasks || [];
        console.log(`✅ 加载到 ${tasks.length} 个任务`);
        setAllTasks(tasks);
      } else {
        console.warn('⚠️ API返回success=false:', result);
        setAllTasks([]);
      }
    } catch (error) {
      console.error('❌ 加载所有任务失败:', error);
      setAllTasks([]);
    }
  };

  const loadSubmittableTasks = async () => {
    try {
      console.log('🔄 正在加载可提交的任务...');
      const result = await api.getSubmittableTasks();
      console.log('📋 可提交任务API响应:', result);
      if (result.success) {
        const tasks = result.tasks || [];
        console.log(`✅ 加载到 ${tasks.length} 个可提交的任务`);
        setSubmittableTasks(tasks);
      } else {
        console.warn('⚠️ API返回success=false:', result);
        setSubmittableTasks([]);
      }
    } catch (error) {
      console.error('❌ 加载可提交任务失败:', error);
      setSubmittableTasks([]);
    }
  };

  const loadChallengeableTasks = async () => {
    try {
      console.log('🔄 正在加载可挑战的任务...');
      const result = await api.getChallengeableTasks();
      console.log('📋 可挑战任务API响应:', result);
      if (result.success) {
        const tasks = result.tasks || [];
        console.log(`✅ 加载到 ${tasks.length} 个可挑战的任务`);
        setChallengeableTasks(tasks);
      } else {
        console.warn('⚠️ API返回success=false:', result);
        setChallengeableTasks([]);
      }
    } catch (error) {
      console.error('❌ 加载可挑战任务失败:', error);
      setChallengeableTasks([]);
    }
  };

  const loadMyJurorDuties = async () => {
    try {
      const result = await api.getMyJurorDuties();
      if (result.success) {
        setMyJurorDuties(result.challenges || []);
      }
    } catch (error) {
      console.error('加载陪审团职责失败:', error);
      setMyJurorDuties([]);
    }
  };

  const handleFundAccount = async () => {
    if (!user || !user.address) {
      alert('请先登录');
      return;
    }
    
    setFunding(true);
    try {
      const amount = parseFloat(fundAmount);
      if (isNaN(amount) || amount <= 0) {
        alert('请输入有效的充值金额');
        setFunding(false);
        return;
      }
      
      const result = await api.fundAccount(user.address, amount);
      if (result.success) {
        addEvent('充值', `成功充值 ${amount} ETH`, 'success');
        alert(`充值成功！\n交易哈希: ${result.tx_hash}\n新余额: ${result.new_balance_eth} ETH\n\n请刷新页面查看最新余额`);
        setFundAmount('10'); // 重置为默认值
      }
    } catch (error) {
      addEvent('充值', `充值失败: ${error.message}`, 'error');
      alert(`充值失败: ${error.message}`);
    } finally {
      setFunding(false);
    }
  };

  const handleRegisterNode = async () => {
    setLoading(true);
    try {
      const result = await api.registerNode(parseFloat(nodeStake));
      addEvent('节点', `节点注册成功! TX: ${result.tx_hash}`, 'success');
      alert(`节点注册成功!\n交易哈希: ${result.tx_hash}`);
    } catch (error) {
      addEvent('节点', `注册失败: ${error.message}`, 'error');
      alert(`注册失败: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleRegisterTask = async () => {
    if (!taskInput.trim()) {
      alert('请输入任务文本');
      return;
    }
    setLoading(true);
    try {
      // 质押金额由平台统一决定，前端不传递 stake_amount
      const result = await api.registerTask(taskInput, 'text-classification');
      addEvent('任务', `任务 #${result.task_id} 注册成功!`, 'success');
      alert(`任务注册成功!\n任务ID: ${result.task_id}\n任务哈希: ${result.task_hash}\n质押金额: ${result.stake_amount || 0.1} ETH（平台统一标准）`);
      setTaskInput('');
      onTaskCreated();
    } catch (error) {
      addEvent('任务', `注册失败: ${error.message}`, 'error');
      alert(`注册失败: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmitResult = async () => {
    if (!selectedTaskForResult) {
      alert('请选择任务');
      return;
    }
    if (!resultJudgment) {
      alert('请先选择违规状态');
      return;
    }
    setLoading(true);
    try {
      const judgment = {
        ...resultJudgment,
        judge_address: user?.address || 'unknown'
      };
      const result = await api.submitResult(selectedTaskForResult.id, judgment);
      addEvent('结果', `任务 #${selectedTaskForResult.id} 结果提交成功!`, 'success');
      alert(`结果提交成功!\n判断: ${result.result.violation_status}\n交易哈希: ${result.tx_hash}`);
      setSelectedTaskForResult(null);
      setResultJudgment(null);
      onResultSubmitted();
      loadSubmittableTasks(); // 刷新列表
    } catch (error) {
      addEvent('结果', `提交失败: ${error.message}`, 'error');
      alert(`提交失败: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateChallenge = async () => {
    if (!selectedTaskForChallenge) {
      alert('请选择任务');
      return;
    }
    if (!challengeJudgment) {
      alert('请先选择违规状态');
      return;
    }
    setLoading(true);
    try {
      const judgment = {
        ...challengeJudgment,
        judge_address: user?.address || 'unknown'
      };
      const result = await api.createChallenge(selectedTaskForChallenge.id, judgment);
      addEvent('挑战', `挑战 #${result.challenge_id} 创建成功!`, 'warning');
      alert(`挑战创建成功!\n判断: ${result.result.violation_status}\n挑战ID: ${result.challenge_id}`);
      setSelectedTaskForChallenge(null);
      setChallengeJudgment(null);
      onChallengeCreated();
      loadChallengeableTasks(); // 刷新列表
    } catch (error) {
      addEvent('挑战', `创建失败: ${error.message}`, 'error');
      alert(`创建失败: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleVote = async () => {
    if (!selectedChallengeForVote) {
      alert('请选择挑战');
      return;
    }
    if (!voteJudgment) {
      alert('请先选择违规状态');
      return;
    }
    setLoading(true);
    try {
      const judgment = {
        ...voteJudgment,
        judge_address: user?.address || 'unknown'
      };
      const result = await api.voteOnChallenge(
        selectedChallengeForVote.id, 
        selectedChallengeForVote.taskId,
        judgment
      );
      addEvent('投票', `挑战 #${selectedChallengeForVote.id} 投票成功!`, 'success');
      alert(`投票成功!\n判断: ${result.result.violation_status}\n交易哈希: ${result.tx_hash}`);
      setSelectedChallengeForVote(null);
      setVoteJudgment(null);
      onVoteSubmitted();
      loadMyJurorDuties(); // 刷新列表
    } catch (error) {
      addEvent('投票', `投票失败: ${error.message}`, 'error');
      alert(`投票失败: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  const getStatusText = (status) => {
    const statusMap = {
      0: 'Registered',
      1: 'Executed',
      2: 'Challenged',
      3: 'Settled'
    };
    return statusMap[status] || 'Unknown';
  };

  const getChallengeStatusText = (status) => {
    const statusMap = {
      0: 'Pending',
      1: 'Voting',
      2: 'Settled'
    };
    return statusMap[status] || 'Unknown';
  };

  return (
    <div className="user-actions">
      <div className="tabs">
        <button 
          className={activeTab === 'register' ? 'active' : ''}
          onClick={() => setActiveTab('register')}
        >
          注册节点
        </button>
        <button 
          className={activeTab === 'task' ? 'active' : ''}
          onClick={() => setActiveTab('task')}
        >
          注册任务
        </button>
        <button 
          className={activeTab === 'result' ? 'active' : ''}
          onClick={() => setActiveTab('result')}
        >
          提交结果
        </button>
        <button 
          className={activeTab === 'challenge' ? 'active' : ''}
          onClick={() => setActiveTab('challenge')}
        >
          创建挑战
        </button>
        <button 
          className={activeTab === 'vote' ? 'active' : ''}
          onClick={() => setActiveTab('vote')}
        >
          投票 {myJurorDuties.length > 0 && `(${myJurorDuties.length})`}
        </button>
        <button 
          className={activeTab === 'fund' ? 'active' : ''}
          onClick={() => setActiveTab('fund')}
        >
          💰 充值
        </button>
      </div>

      <div className="tab-content">
        {activeTab === 'register' && (
          <div className="form-section">
            <h3>注册为陪审团节点</h3>
            <div className="info-box" style={{ marginBottom: '20px' }}>
              <strong>📋 陪审团机制说明：</strong>
              <ul>
                <li><strong>如何成为陪审团？</strong> 点击下方"注册节点"按钮，支付0.01 ETH质押金即可加入陪审团池</li>
                <li><strong>陪审团从哪里来？</strong> 所有通过"注册节点"的用户都会加入陪审团池（jurorPool）</li>
                <li><strong>如何被选中？</strong> 当有挑战创建时，系统会从陪审团池中随机选择3个陪审团进行投票</li>
                <li><strong>质押金额：</strong> 固定0.01 ETH（由平台统一设置，用户无法自定义）</li>
                <li><strong>注意事项：</strong> 每个地址只能注册一次，已注册的用户无法重复注册</li>
              </ul>
            </div>
            <div className="form-group">
              <label>质押金额 (ETH)</label>
              <input
                type="number"
                step="0.01"
                value={nodeStake}
                onChange={(e) => setNodeStake(e.target.value)}
                placeholder="0.01"
                disabled
              />
              <small>质押金额由平台统一设置为 0.01 ETH，用户无法自定义</small>
            </div>
            <button onClick={handleRegisterNode} disabled={loading} className="action-button">
              {loading ? '注册中...' : '注册节点'}
            </button>
          </div>
        )}

        {activeTab === 'task' && (
          <div className="form-section">
            <h3>注册新任务</h3>
            <div className="form-group">
              <label>输入文本</label>
              <textarea
                value={taskInput}
                onChange={(e) => setTaskInput(e.target.value)}
                placeholder="例如: 今天天气真好"
                rows="3"
              />
            </div>
            <div className="form-group">
              <label>质押金额</label>
              <div style={{
                padding: '12px',
                backgroundColor: '#f5f5f5',
                borderRadius: '4px',
                border: '1px solid #e0e0e0',
                fontSize: '14px',
                color: '#333'
              }}>
                <strong style={{color: '#667eea'}}>0.1 ETH</strong>
                <span style={{color: '#666', marginLeft: '8px'}}>（平台统一标准）</span>
              </div>
              <small style={{display: 'block', marginTop: '8px', color: '#666', fontSize: '12px', lineHeight: '1.5'}}>
                💡 <strong>质押机制说明</strong><br/>
                • 质押金额由平台统一设定，确保公平性和安全性<br/>
                • 如果任务结果被挑战且挑战成功，您的质押将被扣除<br/>
                • 扣除的质押会分配给：70%给挑战者（奖励），30%给陪审团（奖励）<br/>
                • 如果结果正确未被挑战，或挑战失败，您的质押不会被扣除
              </small>
            </div>
            <button onClick={handleRegisterTask} disabled={loading} className="action-button">
              {loading ? '注册中...' : '注册任务'}
            </button>
          </div>
        )}

        {activeTab === 'result' && (
          <div className="form-section">
            <h3>提交任务结果</h3>
            {submittableTasks.length === 0 ? (
              <div className="empty-state">
                <p>暂无可以提交结果的任务</p>
                <p className="hint">任务需要处于"Registered"状态才能提交结果</p>
              </div>
            ) : (
              <>
                <div className="form-group">
                  <label>选择任务</label>
                  <div className="task-list">
                    {submittableTasks.map(task => (
                      <div
                        key={task.id}
                        className={`task-select-item ${selectedTaskForResult?.id === task.id ? 'selected' : ''}`}
                        onClick={() => {
                          setSelectedTaskForResult(task);
                          // 从任务哈希或其他地方获取输入文本（这里简化处理）
                          // 实际应用中应该存储任务的原始输入
                        }}
                      >
                        <div className="task-select-header">
                          <strong>任务 #{task.id}</strong>
                          <span className="task-status">{getStatusText(task.status)}</span>
                        </div>
                        <div className="task-select-details">
                          <div>提交者: {task.submitter.slice(0, 10)}...{task.submitter.slice(-8)}</div>
                          <div>质押: {task.stakeAmount} ETH</div>
                          <div className="task-hash">哈希: {task.taskHash.slice(0, 16)}...</div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
                {selectedTaskForResult && (
                  <>
                    <div className="form-group">
                      <label>任务输入文本</label>
                      <div className="task-input-display">
                        {selectedTaskForResult.inputText ? (
                          selectedTaskForResult.inputText
                        ) : (
                          <div>
                            <p style={{ color: '#ef4444' }}>⚠️ 输入文本未找到</p>
                            <p style={{ fontSize: '12px', color: '#666' }}>
                              该任务可能是通过其他方式（如demo.py）注册的，输入文本未存储在系统中。
                              <br />
                              请通过前端重新注册任务以确保输入文本被正确存储。
                            </p>
                          </div>
                        )}
                      </div>
                      <small>请手动选择违规状态</small>
                    </div>
                    
                    <ManualJudgment 
                      onJudgmentChange={setResultJudgment}
                      initialJudgment={resultJudgment}
                    />
                    
                    <button 
                      onClick={handleSubmitResult} 
                      disabled={loading || !resultJudgment} 
                      className="action-button"
                    >
                      {loading ? '提交中...' : '提交结果到链上'}
                    </button>
                  </>
                )}
              </>
            )}
          </div>
        )}

        {activeTab === 'challenge' && (
          <div className="form-section">
            <h3>创建挑战</h3>
            {challengeableTasks.length === 0 ? (
              <div className="empty-state">
                <p>暂无可以挑战的任务</p>
                <p className="hint">任务需要处于"Executed"状态（已提交结果）才能被挑战</p>
                <p className="hint" style={{fontSize: '12px', color: '#666', marginTop: '10px'}}>
                  提示：请先提交一个任务的结果，或者检查链上是否有已执行的任务（打开浏览器控制台查看详细信息）
                </p>
              </div>
            ) : (
              <>
                <div className="form-group">
                  <label>选择要挑战的任务</label>
                  <div className="task-list">
                    {challengeableTasks.map(task => (
                      <div
                        key={task.id}
                        className={`task-select-item ${selectedTaskForChallenge?.id === task.id ? 'selected' : ''}`}
                        onClick={() => setSelectedTaskForChallenge(task)}
                      >
                        <div className="task-select-header">
                          <strong>任务 #{task.id}</strong>
                          <span className="task-status">{getStatusText(task.status)}</span>
                        </div>
                        <div className="task-select-details">
                          <div>结果提交者: {task.resultSubmitter.slice(0, 10)}...{task.resultSubmitter.slice(-8)}</div>
                          <div>质押: {task.stakeAmount} ETH</div>
                          <div className="task-hash">结果哈希: {task.resultHash ? task.resultHash.slice(0, 16) + '...' : 'None'}</div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
                {selectedTaskForChallenge && (
                  <>
                    <div className="form-group">
                      <label>任务输入文本</label>
                      <div className="task-input-display">
                        {selectedTaskForChallenge.inputText ? (
                          selectedTaskForChallenge.inputText
                        ) : (
                          <div>
                            <p style={{ color: '#ef4444' }}>⚠️ 输入文本未找到</p>
                            <p style={{ fontSize: '12px', color: '#666' }}>
                              该任务可能是通过其他方式（如demo.py）注册的，输入文本未存储在系统中。
                              <br />
                              请通过前端重新注册任务以确保输入文本被正确存储。
                            </p>
                          </div>
                        )}
                      </div>
                      <small>请手动选择违规状态，如果与链上结果不同，挑战将成功</small>
                    </div>
                    
                    <ManualJudgment 
                      onJudgmentChange={setChallengeJudgment}
                      initialJudgment={challengeJudgment}
                    />
                    
                    <button 
                      onClick={handleCreateChallenge} 
                      disabled={loading || !challengeJudgment} 
                      className="action-button"
                    >
                      {loading ? '创建中...' : '创建挑战'}
                    </button>
                  </>
                )}
              </>
            )}
          </div>
        )}

        {activeTab === 'vote' && (
          <div className="form-section">
            <h3>我的陪审团职责</h3>
            {myJurorDuties.length === 0 ? (
              <div className="empty-state">
                <p>您目前没有被选为任何挑战的陪审团</p>
                <p className="hint">当有挑战创建时，系统会随机选择3个已注册的节点作为陪审团</p>
                <p className="hint">请确保您已注册为节点，并等待被选中</p>
              </div>
            ) : (
              <>
                <div className="form-group">
                  <label>选择需要投票的挑战（点击进入争议详情页进行投票）</label>
                  <div className="challenge-list">
                    {myJurorDuties.map(challenge => (
                      <div
                        key={challenge.id}
                        className="challenge-select-item clickable"
                        onClick={() => {
                          if (onNavigateToChallenge) {
                            onNavigateToChallenge(challenge);
                          } else {
                            alert('导航功能未配置');
                          }
                        }}
                      >
                        <div className="challenge-select-header">
                          <strong>挑战 #{challenge.id}</strong>
                          <span className={`challenge-status status-${getChallengeStatusText(challenge.status).toLowerCase()}`}>
                            {getChallengeStatusText(challenge.status)}
                          </span>
                        </div>
                        <div className="challenge-select-details">
                          <div>任务ID: {challenge.taskId}</div>
                          <div>挑战者: {challenge.challenger.slice(0, 10)}...{challenge.challenger.slice(-8)}</div>
                          <div>投票统计: {challenge.votesForChallenger} 支持挑战者, {challenge.votesForSubmitter} 支持提交者</div>
                          <div>陪审团: {challenge.jurors.length} 人</div>
                        </div>
                        <div style={{ marginTop: '10px', color: '#667eea', fontSize: '14px' }}>
                          👆 点击进入争议详情页进行投票
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </>
            )}
          </div>
        )}

        {activeTab === 'fund' && (
          <div className="form-section">
            <h3>💰 账户充值</h3>
            <div className="form-group">
              <label>当前账户地址</label>
              <div className="address-display">
                <code>{user?.address || 'N/A'}</code>
              </div>
            </div>
            <div className="form-group">
              <label>当前余额</label>
              <div className="balance-display">
                <strong>{user?.balance || '0'} ETH</strong>
              </div>
            </div>
            <div className="form-group">
              <label>充值金额 (ETH)</label>
              <input
                type="number"
                step="0.1"
                min="0.1"
                value={fundAmount}
                onChange={(e) => setFundAmount(e.target.value)}
                placeholder="10"
              />
              <small>从Anvil默认账户转账ETH到您的账户（默认10 ETH）</small>
            </div>
            <div className="info-box">
              <strong>💡 提示：</strong>
              <ul>
                <li>新注册的用户会自动获得10 ETH</li>
                <li>如果余额不足，可以在这里充值</li>
                <li>充值金额会从Anvil的默认账户转账</li>
                <li>充值后请刷新页面查看新余额</li>
              </ul>
            </div>
            <button 
              onClick={handleFundAccount} 
              disabled={funding || !user} 
              className="action-button"
            >
              {funding ? '充值中...' : '充值'}
            </button>
          </div>
        )}
      </div>
    </div>
  );
}

export default UserActions;
