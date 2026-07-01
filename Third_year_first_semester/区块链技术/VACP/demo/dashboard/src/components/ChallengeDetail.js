import React, { useState, useEffect } from 'react';
import './ChallengeDetail.css';
import api from '../api';
import ManualJudgment from './ManualJudgment';

const ChallengeDetail = ({ challenge, user, tasks, challenges, onBack, onVoteSubmitted, addEvent }) => {
  // 如果传入的不是真正的挑战对象（缺少关键字段），尝试从challenges数组中查找
  let actualChallenge = challenge;
  if (!challenge.challenger && !challenge.jurors && challenge.challengeId !== undefined) {
    // 这是一个任务对象，需要找到真正的挑战对象
    actualChallenge = challenges?.find(c => c.id === challenge.challengeId);
    if (!actualChallenge) {
      console.error('未找到挑战对象，challengeId:', challenge.challengeId);
    }
  }
  
  const task = tasks.find(t => t.id === (actualChallenge?.taskId || challenge.taskId));
  const [isVoting, setIsVoting] = useState(false);
  const [isSettling, setIsSettling] = useState(false);
  const [voteJudgment, setVoteJudgment] = useState(null);
  const [hasVoted, setHasVoted] = useState(false);
  const [checkingVote, setCheckingVote] = useState(true);

  // 使用实际的挑战对象
  const displayChallenge = actualChallenge || challenge;
  
  // 检查当前用户是否是陪审员
  const isJuror = displayChallenge.jurors && displayChallenge.jurors.length > 0 && user &&
    displayChallenge.jurors.some(juror => juror.toLowerCase() === user.address.toLowerCase());
  
  // 调试信息
  useEffect(() => {
    console.log('ChallengeDetail Debug:', {
      challengeId: displayChallenge.id,
      challengeStatus: displayChallenge.status,
      hasJurors: !!displayChallenge.jurors,
      jurors: displayChallenge.jurors,
      userAddress: user?.address,
      isJuror: isJuror,
      isActualChallenge: actualChallenge === challenge
    });
  }, [displayChallenge, user, isJuror, actualChallenge, challenge]);

  // 检查用户是否已投票
  useEffect(() => {
    const checkVoteStatus = async () => {
      if (!isJuror || !user || displayChallenge.status !== 1) {
        setCheckingVote(false);
        return;
      }

      try {
        const result = await api.checkJurorVote(displayChallenge.id, user.address);
        if (result.success) {
          setHasVoted(result.has_voted === true);
        }
      } catch (error) {
        console.error('检查投票状态失败:', error);
      } finally {
        setCheckingVote(false);
      }
    };

    checkVoteStatus();
  }, [displayChallenge.id, displayChallenge.status, isJuror, user]);

  // 检查是否可以结算（投票完成且状态不是已结算）
  const canSettle = displayChallenge.status === 1 &&
    (displayChallenge.votesForChallenger + displayChallenge.votesForSubmitter) >= 3;

  const handleVote = async () => {
    if (!user || isVoting || !voteJudgment) {
      if (!voteJudgment) {
        alert('请先选择分析模式');
      }
      return;
    }

    setIsVoting(true);
    try {
      // voteJudgment 现在包含 use_ai, model_id, judgment 字段
      const judgmentData = {
        use_ai: voteJudgment.use_ai,
        model_id: voteJudgment.model_id,
        judgment: voteJudgment.judgment ? {
          ...voteJudgment.judgment,
          judge_address: user?.address || 'unknown'
        } : null
      };
      const result = await api.voteOnChallenge(displayChallenge.id, displayChallenge.taskId, judgmentData);
      if (result.success) {
        const modeText = result.analysis_mode === 'ai' ? 'AI分析' : '手动判断';
        addEvent('投票', `为争议 #${displayChallenge.id} 投票成功！（${modeText}）`, 'info');
        setHasVoted(true); // 标记为已投票
        // 通知父组件刷新数据（不刷新整个页面）
        if (onVoteSubmitted) {
          onVoteSubmitted();
        }
        // 显示成功消息，但保持在当前页面
        alert(`投票提交成功！\n模式: ${modeText}\n判断: ${result.result?.violation_status || '已提交'}`);
      }
    } catch (error) {
      console.error('Vote failed:', error);
      addEvent('投票', `投票失败: ${error.message}`, 'error');
    } finally {
      setIsVoting(false);
    }
  };

  const handleSettle = async () => {
    if (!user || isSettling) return;

    setIsSettling(true);
    try {
        const result = await api.settleChallenge(displayChallenge.id);
      if (result.success) {
        addEvent('结算', `争议 #${displayChallenge.id} 结算成功！`, 'success');
        alert(`争议结算成功！\n${result.message || ''}`);
        // 通知父组件刷新数据（不刷新整个页面）
        if (onVoteSubmitted) {
          onVoteSubmitted();
        }
      }
    } catch (error) {
      console.error('Settlement failed:', error);
      addEvent('结算', `结算失败: ${error.message}`, 'error');
    } finally {
      setIsSettling(false);
    }
  };

  return (
    <div className="challenge-detail-container">
      <div className="challenge-detail-header">
        <button className="back-btn" onClick={onBack}>
          ← 返回列表
        </button>
        <h1>⚔️ 争议详情</h1>
      </div>

      <div className="challenge-detail-content">
        <div className="challenge-card">
          <div className="challenge-info">
            <h3>争议信息</h3>
            <div className="info-grid">
              <div className="info-item">
                <label>挑战ID:</label>
                <span>#{displayChallenge.id}</span>
              </div>
              <div className="info-item">
                <label>相关留言:</label>
                <span>#{displayChallenge.taskId}</span>
              </div>
              <div className="info-item">
                <label>挑战者:</label>
                <span>{displayChallenge.challenger?.slice(0, 6)}...{displayChallenge.challenger?.slice(-4)}</span>
              </div>
              <div className="info-item">
                <label>状态:</label>
                <span className={`status-${displayChallenge.status}`}>
                  {displayChallenge.status === 0 ? '待投票' :
                   displayChallenge.status === 1 ? '投票中' : '已结算'}
                </span>
              </div>
            </div>
          </div>

          {task && (
            <div className="related-post">
              <h3>相关留言</h3>
              <div className="post-preview">
                <p>{task.inputText || '内容加载中...'}</p>
                <div className="post-meta">
                  <span>发布者: {task.submitter?.slice(0, 6)}...</span>
                  <span>质押: {task.stakeAmount} ETH</span>
                </div>
              </div>
            </div>
          )}

          <div className="voting-progress">
            <h3>投票进度</h3>
            <div className="vote-stats">
              <div className="vote-count">
                <span className="count">{displayChallenge.votesForChallenger || 0}</span>
                <span className="label">支持挑战者</span>
              </div>
              <div className="vote-count">
                <span className="count">{displayChallenge.votesForSubmitter || 0}</span>
                <span className="label">支持原结果</span>
              </div>
            </div>
          </div>

          <div className="juror-info">
            <h3>陪审团信息</h3>
            <p>该争议已随机选择3名陪审团成员进行投票。</p>
            {displayChallenge.jurors && displayChallenge.jurors.length > 0 ? (
              <div className="jurors-list">
                {displayChallenge.jurors.map((juror, index) => (
                  <div key={index} className="juror-item">
                    👤 {juror?.slice(0, 8)}...{juror?.slice(-6)}
                    {user && juror.toLowerCase() === user.address.toLowerCase() && (
                      <span className="current-user-badge">您</span>
                    )}
                  </div>
                ))}
              </div>
            ) : (
              <p style={{ color: '#f59e0b' }}>⚠️ 陪审团数据未加载，请刷新页面</p>
            )}
          </div>

          {/* 调试信息 */}
          {user && (
            <div style={{ padding: '15px', background: '#f8fafc', borderRadius: '8px', marginBottom: '20px', fontSize: '12px', color: '#64748b', border: '1px solid #2563eb' }}>
              <p><strong>🔍 调试信息:</strong></p>
              <p>用户地址: {user.address}</p>
              <p>挑战状态: {displayChallenge.status} ({displayChallenge.status === 0 ? '待投票' : displayChallenge.status === 1 ? '投票中' : '已结算'})</p>
              <p>是否有陪审团数据: {displayChallenge.jurors ? '是' : '否'}</p>
              <p>陪审团数量: {displayChallenge.jurors?.length || 0}</p>
              <p>投票统计: 挑战者 {displayChallenge.votesForChallenger || 0} : {displayChallenge.votesForSubmitter || 0} 提交者</p>
              <p>是否是陪审员: {isJuror ? '✅ 是' : '❌ 否'}</p>
              <p>是否找到真正的挑战对象: {actualChallenge === challenge ? '❌ 否（使用的是任务对象）' : '✅ 是'}</p>
              <p style={{ color: displayChallenge.status === 2 ? '#f59e0b' : '#a0aec0', marginTop: '10px' }}>
                {displayChallenge.status === 2 ? '⚠️ 挑战已结算，但投票统计为0，可能是自动结算或数据异常' : ''}
              </p>
              {displayChallenge.jurors && displayChallenge.jurors.length > 0 ? (
                <div style={{ marginTop: '10px' }}>
                  <p><strong>陪审团列表:</strong></p>
                  {displayChallenge.jurors.map((j, idx) => (
                    <p key={idx} style={{ marginLeft: '20px', fontSize: '11px' }}>
                      {j} {j.toLowerCase() === user.address.toLowerCase() ? '← 您' : ''}
                    </p>
                  ))}
                </div>
              ) : (
                <p style={{ color: '#f59e0b', marginTop: '10px' }}>
                  ⚠️ 陪审团数据为空，可能是：
                  <br />1. 挑战已结算，陪审团数据被清除
                  <br />2. 合约调用失败
                  <br />3. 挑战创建时未正确选择陪审团
                  <br />4. 前端传递的是任务对象而不是挑战对象
                </p>
              )}
              <p style={{ fontSize: '10px', color: '#666', marginTop: '10px' }}>
                完整挑战对象: {JSON.stringify(displayChallenge, null, 2)}
              </p>
            </div>
          )}

          {/* 投票按钮 - 只有陪审员且在投票状态下才能投票 */}
          {isJuror && displayChallenge.status === 1 && (
            <div className="voting-actions">
              <h3>投票表决</h3>
              {checkingVote ? (
                <p>正在检查投票状态...</p>
              ) : hasVoted ? (
                <div className="voted-message">
                  <p>✅ 您已经完成投票</p>
                  <p style={{ fontSize: '14px', color: '#a0aec0', marginTop: '10px' }}>
                    请等待其他陪审团成员完成投票
                  </p>
                </div>
              ) : (
                <>
                  <p>作为陪审员，请手动选择违规状态进行投票：</p>
                  <ManualJudgment 
                    onJudgmentChange={setVoteJudgment}
                    initialJudgment={voteJudgment}
                  />
                  <button
                    className="vote-btn vote-submit"
                    onClick={handleVote}
                    disabled={isVoting || !voteJudgment}
                  >
                    {isVoting ? '投票中...' : '提交投票'}
                  </button>
                </>
              )}
            </div>
          )}

          {/* 结算按钮 - 投票完成后可以结算 */}
          {canSettle && (
            <div className="settlement-actions">
              <h3>争议结算</h3>
              <p>投票已完成，现在可以结算争议并分配奖励。</p>
              <button
                className="settle-btn"
                onClick={handleSettle}
                disabled={isSettling}
              >
                {isSettling ? '结算中...' : '⚖️ 结算争议'}
              </button>
            </div>
          )}

          {/* 状态说明 */}
          {displayChallenge.status === 2 && (
            <div className="status-message settled">
              <h3>✅ 争议已结算</h3>
              <p>该争议已经完成结算，奖励已分配给投票正确的一方。</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default ChallengeDetail;