import React, { useState, useEffect, useCallback, useRef } from 'react';
import './UserCenter.css';
import api from '../api';

const UserCenter = ({ user, tasks, challenges, onBack, addEvent, onNavigateToChallenge }) => {
  const [myPosts, setMyPosts] = useState([]);
  const [myChallenges, setMyChallenges] = useState([]);
  const [myJurorDuties, setMyJurorDuties] = useState([]);
  const [activeTab, setActiveTab] = useState('posts');
  
  // 声誉相关
  const [reputation, setReputation] = useState(null);
  const [loadingReputation, setLoadingReputation] = useState(false);
  
  // 注册节点相关
  const [nodeStake, setNodeStake] = useState('0.01');
  const [registeringNode, setRegisteringNode] = useState(false);
  
  // 充值相关
  const [fundAmount, setFundAmount] = useState('10');
  const [funding, setFunding] = useState(false);

  // 使用ref来避免重复加载声誉
  const reputationLoadedRef = useRef(false);
  const userAddressRef = useRef(null);

  // 使用useCallback稳定函数引用
  const loadReputation = useCallback(async (address) => {
    if (!address) return;
    
    // 如果地址没变化且已经加载过，跳过
    if (userAddressRef.current === address && reputationLoadedRef.current) {
      return;
    }
    
    setLoadingReputation(true);
    try {
      const result = await api.getReputation(address);
      if (result.success) {
        setReputation(result.reputation);
        reputationLoadedRef.current = true;
        userAddressRef.current = address;
      }
    } catch (error) {
      console.error('Failed to load reputation:', error);
      // 如果获取失败，使用默认值
      setReputation({
        score: 500,
        totalVotes: 0,
        correctVotes: 0,
        maliciousActions: 0,
        history: []
      });
      reputationLoadedRef.current = true;
      userAddressRef.current = address;
    } finally {
      setLoadingReputation(false);
    }
  }, []);

  // 使用useEffect直接处理数据过滤，避免useCallback的依赖问题
  useEffect(() => {
    if (!user?.address) {
      setMyPosts([]);
      setMyChallenges([]);
      return;
    }

    // 我的留言
    const myTasks = tasks.filter(task =>
      task.submitter?.toLowerCase() === user.address.toLowerCase()
    );
    setMyPosts(myTasks);

    // 我发起的挑战
    const myChallengeList = challenges.filter(challenge =>
      challenge.challenger?.toLowerCase() === user.address.toLowerCase()
    );
    setMyChallenges(myChallengeList);
  }, [tasks, challenges, user?.address]);

  // 单独处理陪审团职责的加载
  useEffect(() => {
    if (!user?.address) {
      setMyJurorDuties([]);
      return;
    }

    const loadJurorDuties = async () => {
      try {
        const result = await api.getMyJurorDuties();
        if (result.success) {
          setMyJurorDuties(result.challenges || []);
        }
      } catch (error) {
        console.error('Failed to load juror duties:', error);
      }
    };

    loadJurorDuties();
  }, [user?.address]);

  // 只在user.address变化时重新加载声誉
  useEffect(() => {
    const currentAddress = user?.address;
    if (currentAddress && currentAddress !== userAddressRef.current) {
      reputationLoadedRef.current = false;
      loadReputation(currentAddress);
    } else if (!currentAddress) {
      // 用户登出时重置
      reputationLoadedRef.current = false;
      userAddressRef.current = null;
      setReputation(null);
    }
  }, [user?.address, loadReputation]);

  const getReputationLevel = (score) => {
    if (score >= 800) return { level: '高声誉', color: '#10b981', icon: '⭐' };
    if (score >= 500) return { level: '中等声誉', color: '#f59e0b', icon: '✨' };
    return { level: '低声誉', color: '#ef4444', icon: '⚠️' };
  };

  const getReputationPercentage = () => {
    if (!reputation || reputation.totalVotes === 0) return 0;
    return Math.round((reputation.correctVotes / reputation.totalVotes) * 100);
  };

  const getStatusText = (status) => {
    const statusMap = {
      0: '待审核',
      1: '已审核',
      2: '争议中',
      3: '已结案'
    };
    return statusMap[status] || '未知';
  };

  const getChallengeStatusText = (status) => {
    const statusMap = {
      0: '待投票',
      1: '投票中',
      2: '已结算'
    };
    return statusMap[status] || '未知';
  };

  const formatTime = (timestamp) => {
    const date = new Date(timestamp * 1000);
    return date.toLocaleString('zh-CN');
  };

  const handleRegisterNode = async () => {
    setRegisteringNode(true);
    try {
      const result = await api.registerNode(parseFloat(nodeStake));
      if (addEvent) {
        addEvent('节点', `节点注册成功! TX: ${result.tx_hash}`, 'success');
      }
      alert(`节点注册成功!\n交易哈希: ${result.tx_hash}`);
    } catch (error) {
      if (addEvent) {
        addEvent('节点', `注册失败: ${error.message}`, 'error');
      }
      alert(`注册失败: ${error.message}`);
    } finally {
      setRegisteringNode(false);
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
        if (addEvent) {
          addEvent('充值', `成功充值 ${amount} ETH`, 'success');
        }
        alert(`充值成功！\n交易哈希: ${result.tx_hash}\n新余额: ${result.new_balance_eth} ETH\n\n请刷新页面查看最新余额`);
        setFundAmount('10'); // 重置为默认值
      }
    } catch (error) {
      if (addEvent) {
        addEvent('充值', `充值失败: ${error.message}`, 'error');
      }
      alert(`充值失败: ${error.message}`);
    } finally {
      setFunding(false);
    }
  };

  return (
    <div className="user-center-container">
      <div className="user-center-header">
        <button className="back-btn" onClick={onBack}>
          ← 返回论坛
        </button>
        <h1>👤 个人中心</h1>
      </div>

      <div className="user-profile">
        <div className="profile-card">
          <div className="profile-avatar">
            👤
          </div>
          <div className="profile-info">
            <h2>{user?.username || '匿名用户'}</h2>
            <p className="wallet-address">
              钱包地址: {user?.address}
            </p>
            <div className="profile-stats">
              <div className="stat-item">
                <span className="stat-value">{user?.balance || '0'}</span>
                <span className="stat-label">ETH余额</span>
              </div>
              <div className="stat-item">
                <span className="stat-value">{myPosts.length}</span>
                <span className="stat-label">发布留言</span>
              </div>
              <div className="stat-item">
                <span className="stat-value">{myChallenges.length}</span>
                <span className="stat-label">发起挑战</span>
              </div>
              <div className="stat-item">
                <span className="stat-value">{myJurorDuties.length}</span>
                <span className="stat-label">陪审职责</span>
              </div>
              <div className="stat-item reputation-stat">
                <span className="stat-value" style={{ color: reputation ? getReputationLevel(reputation.score).color : '#60a5fa' }}>
                  {loadingReputation ? '...' : (reputation?.score || 500)}
                </span>
                <span className="stat-label">声誉分数</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="user-content">
        <div className="content-tabs">
          <button
            className={`tab-btn ${activeTab === 'posts' ? 'active' : ''}`}
            onClick={() => setActiveTab('posts')}
          >
            📝 我的留言 ({myPosts.length})
          </button>
          <button
            className={`tab-btn ${activeTab === 'challenges' ? 'active' : ''}`}
            onClick={() => setActiveTab('challenges')}
          >
            ⚔️ 我的挑战 ({myChallenges.length})
          </button>
          <button
            className={`tab-btn ${activeTab === 'juror' ? 'active' : ''}`}
            onClick={() => setActiveTab('juror')}
          >
            ⚖️ 陪审职责 ({myJurorDuties.length})
          </button>
          <button
            className={`tab-btn ${activeTab === 'account' ? 'active' : ''}`}
            onClick={() => setActiveTab('account')}
          >
            ⚙️ 账户管理
          </button>
        </div>

        <div className="content-area">
          {activeTab === 'posts' && (
            <div className="posts-section">
              <h3>我的留言</h3>
              {myPosts.length === 0 ? (
                <div className="empty-state">
                  <p>您还没有发布任何留言</p>
                  <button onClick={() => window.location.hash = '#create-post'}>
                    ✍️ 发布第一条留言
                  </button>
                </div>
              ) : (
                <div className="posts-list">
                  {myPosts.map(post => (
                    <div key={post.id} className="user-post-item">
                      <div className="post-header">
                        <span className="post-id">#{post.id}</span>
                        <span className="post-status">
                          {getStatusText(post.status)}
                        </span>
                        <span className="post-time">
                          {formatTime(post.createdAt)}
                        </span>
                      </div>
                      <div className="post-content">
                        {post.inputText || '内容加载中...'}
                      </div>
                      <div className="post-meta">
                        <span>质押: {post.stakeAmount} ETH</span>
                        {post.resultHash && (
                          <span>已提交AI结果</span>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {activeTab === 'challenges' && (
            <div className="challenges-section">
              <h3>我的挑战</h3>
              {myChallenges.length === 0 ? (
                <div className="empty-state">
                  <p>您还没有发起任何挑战</p>
                </div>
              ) : (
                <div className="challenges-list">
                  {myChallenges.map(challenge => {
                    const relatedTask = tasks.find(t => t.id === challenge.taskId);
                    return (
                      <div key={challenge.id} className="user-challenge-item">
                        <div className="challenge-header">
                          <span className="challenge-id">#{challenge.id}</span>
                          <span className="challenge-status">
                            {getChallengeStatusText(challenge.status)}
                          </span>
                        </div>
                        <div className="challenge-target">
                          <strong>针对留言:</strong> #{challenge.taskId}
                          {relatedTask && (
                            <p className="target-content">
                              {relatedTask.inputText?.slice(0, 100)}...
                            </p>
                          )}
                        </div>
                        <div className="challenge-votes">
                          <span>支持挑战者: {challenge.votesForChallenger || 0}</span>
                          <span>支持原结果: {challenge.votesForSubmitter || 0}</span>
                        </div>
                      </div>
                    );
                  })}
                </div>
              )}
            </div>
          )}

          {activeTab === 'juror' && (
            <div className="juror-section">
              <h3>陪审职责</h3>
              {myJurorDuties.length === 0 ? (
                <div className="empty-state">
                  <p>您当前没有陪审职责</p>
                  <p>系统会随机选择已注册的节点作为陪审团</p>
                </div>
              ) : (
                <div className="juror-duties-list">
                  {myJurorDuties.map(duty => {
                    const relatedTask = tasks.find(t => t.id === duty.taskId);
                    return (
                      <div key={duty.id} className="juror-duty-item">
                        <div className="duty-header">
                          <span className="duty-id">挑战 #{duty.id}</span>
                          <span className="duty-status urgent">
                            需要投票
                          </span>
                        </div>
                        <div className="duty-details">
                          <p><strong>任务ID:</strong> #{duty.taskId}</p>
                          {relatedTask && (
                            <p><strong>留言内容:</strong> {relatedTask.inputText?.slice(0, 100)}...</p>
                          )}
                          <p><strong>挑战者:</strong> {duty.challenger?.slice(0, 6)}...{duty.challenger?.slice(-4)}</p>
                          <div className="duty-votes">
                            <span>当前投票: {duty.votesForChallenger || 0} : {duty.votesForSubmitter || 0}</span>
                          </div>
                        </div>
                        <button
                          className="vote-now-btn"
                          onClick={() => {
                            if (onNavigateToChallenge) {
                              // 找到对应的挑战对象
                              const challenge = challenges.find(c => c.id === duty.id);
                              if (challenge) {
                                onNavigateToChallenge(challenge);
                              } else {
                                alert(`挑战 #${duty.id} 未找到，可能已被结算`);
                              }
                            } else {
                              alert('导航功能未配置');
                            }
                          }}
                        >
                          ⚖️ 立即投票
                        </button>
                      </div>
                    );
                  })}
                </div>
              )}
            </div>
          )}

          {activeTab === 'account' && (
            <div className="account-section">
              <h3>账户管理</h3>
              
              {/* 声誉信息 */}
              <div className="account-card reputation-card">
                <h4>⭐ 声誉信息</h4>
                {loadingReputation ? (
                  <div className="reputation-loading">
                    <p>加载中...</p>
                  </div>
                ) : (
                  <>
                    <div className="reputation-overview">
                      <div className="reputation-score-display">
                        <div className="reputation-level" style={{ color: getReputationLevel(reputation?.score || 500).color }}>
                          <span className="reputation-icon">{getReputationLevel(reputation?.score || 500).icon}</span>
                          <span className="reputation-level-text">{getReputationLevel(reputation?.score || 500).level}</span>
                        </div>
                        <div className="reputation-score-value" style={{ color: getReputationLevel(reputation?.score || 500).color }}>
                          {reputation?.score || 500} / 1000
                        </div>
                      </div>
                      <div className="reputation-progress-bar">
                        <div 
                          className="reputation-progress-fill" 
                          style={{ 
                            width: `${((reputation?.score || 500) / 1000) * 100}%`,
                            backgroundColor: getReputationLevel(reputation?.score || 500).color
                          }}
                        />
                      </div>
                    </div>
                    
                    <div className="reputation-stats-grid">
                      <div className="reputation-stat-item">
                        <span className="reputation-stat-label">总投票数</span>
                        <span className="reputation-stat-value">{reputation?.totalVotes || 0}</span>
                      </div>
                      <div className="reputation-stat-item">
                        <span className="reputation-stat-label">正确投票</span>
                        <span className="reputation-stat-value" style={{ color: '#10b981' }}>
                          {reputation?.correctVotes || 0}
                        </span>
                      </div>
                      <div className="reputation-stat-item">
                        <span className="reputation-stat-label">准确率</span>
                        <span className="reputation-stat-value" style={{ color: '#60a5fa' }}>
                          {reputation?.totalVotes > 0 ? `${getReputationPercentage()}%` : 'N/A'}
                        </span>
                      </div>
                      <div className="reputation-stat-item">
                        <span className="reputation-stat-label">恶意行为</span>
                        <span className="reputation-stat-value" style={{ color: '#ef4444' }}>
                          {reputation?.maliciousActions || 0}
                        </span>
                      </div>
                    </div>
                    
                    <div className="info-box">
                      <strong>📋 声誉机制说明：</strong>
                      <ul>
                        <li><strong>初始声誉：</strong>新节点注册时，声誉分数为500分（中等）</li>
                        <li><strong>投票正确：</strong>每次投票与最终结果一致，声誉+10分</li>
                        <li><strong>投票错误：</strong>每次投票与最终结果不一致，声誉-5分</li>
                        <li><strong>恶意行为：</strong>提交错误结果、恶意挑战等，声誉-50分</li>
                        <li><strong>声誉等级：</strong>
                          <ul style={{ marginTop: '5px', paddingLeft: '20px' }}>
                            <li>高声誉（800-1000）：优秀节点，获得更多奖励和优先权</li>
                            <li>中等声誉（500-799）：普通节点，正常参与</li>
                            <li>低声誉（0-499）：表现不佳，可能被限制参与</li>
                          </ul>
                        </li>
                      </ul>
                    </div>
                  </>
                )}
              </div>
              
              {/* 注册节点 */}
              <div className="account-card">
                <h4>🔧 注册为陪审团节点</h4>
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
                <button 
                  onClick={handleRegisterNode} 
                  disabled={registeringNode} 
                  className="action-button"
                >
                  {registeringNode ? '注册中...' : '注册节点'}
                </button>
              </div>

              {/* 账户充值 */}
              <div className="account-card">
                <h4>💰 账户充值</h4>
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
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default UserCenter;