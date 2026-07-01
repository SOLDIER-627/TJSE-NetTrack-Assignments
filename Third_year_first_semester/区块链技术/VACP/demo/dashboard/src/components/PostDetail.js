import React, { useState, useEffect } from 'react';
import './PostDetail.css';
import api from '../api';
import ManualJudgment from './ManualJudgment';

const PostDetail = ({ post, user, challenges, onBack, onChallengeCreated, addEvent, onPostDeleted }) => {
  const [aiResult, setAiResult] = useState(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [relatedChallenge, setRelatedChallenge] = useState(null);
  const [judgment, setJudgment] = useState(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    if (post && post.inputText) {
      loadAIDetails();
      findRelatedChallenge();
    }
  }, [post]);

  const loadAIDetails = async () => {
    // 从任务数据中获取已提交的审核结果
    if (post.submittedResult) {
      setAiResult({
        violation_status: post.submittedResult.violation_status,
        is_violation: post.submittedResult.is_violation,
        violation_type: post.submittedResult.violation_type || '',
        confidence: post.submittedResult.confidence ? `${(post.submittedResult.confidence * 100).toFixed(1)}%` : '90%',
        label: post.submittedResult.label || (post.submittedResult.is_violation ? 'NEGATIVE' : 'POSITIVE'),
        score: post.submittedResult.confidence || 0.9
      });
    } else {
      setAiResult(null);
    }
    setIsAnalyzing(false);
  };

  const findRelatedChallenge = () => {
    const challenge = challenges.find(c => c.taskId === post.id);
    setRelatedChallenge(challenge);
  };

  const handleCreateChallenge = async () => {
    if (!judgment) {
      alert('请先选择分析模式');
      return;
    }
    try {
      // judgment 现在包含 use_ai, model_id, judgment 字段
      const judgmentData = {
        use_ai: judgment.use_ai,
        model_id: judgment.model_id,
        judgment: judgment.judgment ? {
          ...judgment.judgment,
          judge_address: user?.address || 'unknown'
        } : null
      };
      const result = await api.createChallenge(post.id, judgmentData);
      if (result.success) {
        const modeText = result.analysis_mode === 'ai' ? 'AI分析' : '手动判断';
        addEvent('挑战', `对留言 #${post.id} 发起挑战成功（${modeText}）`, 'warning');
        onChallengeCreated();
        // 重新加载挑战信息
        setTimeout(findRelatedChallenge, 1000);
      }
    } catch (error) {
      addEvent('挑战', `挑战创建失败：${error.message}`, 'error');
      alert(`挑战创建失败：${error.message}`);
    }
  };

  const handleSubmitResult = async () => {
    if (!judgment) {
      alert('请先选择分析模式');
      return;
    }
    setIsSubmitting(true);
    try {
      // judgment 现在包含 use_ai, model_id, judgment 字段
      const judgmentData = {
        use_ai: judgment.use_ai,
        model_id: judgment.model_id,
        judgment: judgment.judgment ? {
          ...judgment.judgment,
          judge_address: user?.address || 'unknown'
        } : null
      };
      const result = await api.submitResult(post.id, judgmentData);
      if (result.success) {
        const modeText = result.analysis_mode === 'ai' ? 'AI分析' : '手动判断';
        addEvent('结果', `任务 #${post.id} 结果提交成功!（${modeText}）`, 'success');
        alert(`结果提交成功!\n模式: ${modeText}\n判断: ${result.result.violation_status}`);
        // 重新加载AI结果数据（不刷新整个页面）
        setTimeout(() => {
          loadAIDetails();
        }, 1000);
      }
    } catch (error) {
      addEvent('结果', `提交失败: ${error.message}`, 'error');
      alert(`提交失败: ${error.message}`);
    } finally {
      setIsSubmitting(false);
    }
  };

  const getViolationType = (aiResult) => {
    if (!aiResult || !aiResult.is_violation) return null;

    const input = post.inputText?.toLowerCase() || '';
    if (input.includes('广告') || input.includes('推广')) return '广告';
    if (input.includes('垃圾') || input.includes('spam')) return '垃圾信息';
    if (input.includes('仇恨') || input.includes('歧视')) return '仇恨言论';
    if (input.includes('暴力') || input.includes('kill')) return '暴力内容';
    if (input.includes('色情') || input.includes('成人')) return '成人内容';

    return '其他违规';
  };

  const formatTime = (timestamp) => {
    const date = new Date(timestamp * 1000);
    return date.toLocaleString('zh-CN');
  };

  return (
    <div className="post-detail-container">
      <div className="post-detail-header">
        <button className="back-btn" onClick={onBack}>
          ← 返回列表
        </button>
        <h1>📄 留言详情</h1>
      </div>

      <div className="post-detail-content">
        <div className="post-card">
          <div className="post-header">
            <div className="post-author">
              <div className="author-avatar">
                👤
              </div>
              <div className="author-info">
                <span className="author-name">
                  匿名用户_{post.submitter.slice(-6)}
                </span>
                <span className="post-time">{formatTime(post.createdAt)}</span>
                <span className="task-id">任务ID: #{post.id}</span>
              </div>
            </div>
            <div className="post-status">
              <span className="stake-badge">
                质押 {post.stakeAmount} ETH
              </span>
            </div>
          </div>

          <div className="post-content">
            <h3>📝 留言内容</h3>
            <p className="post-text">
              {post.inputText || '内容加载中...'}
            </p>
          </div>

          <div className="ai-analysis-section">
            <h3>📋 审核分析</h3>
            {post.status === 0 ? (
              // 任务还未提交结果，显示手动选择界面
              <div className="manual-judgment-section">
                <p style={{ marginBottom: '15px', color: '#a0aec0' }}>
                  该留言尚未提交审核结果，请手动选择违规状态：
                </p>
                <ManualJudgment 
                  onJudgmentChange={setJudgment}
                  initialJudgment={judgment}
                />
                <button
                  className="submit-result-btn"
                  onClick={handleSubmitResult}
                  disabled={isSubmitting || !judgment}
                  style={{
                    marginTop: '20px',
                    padding: '12px 24px',
                    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                    color: 'white',
                    border: 'none',
                    borderRadius: '8px',
                    cursor: isSubmitting || !judgment ? 'not-allowed' : 'pointer',
                    opacity: isSubmitting || !judgment ? 0.6 : 1,
                    fontSize: '14px',
                    fontWeight: '600'
                  }}
                >
                  {isSubmitting ? '提交中...' : '提交审核结果'}
                </button>
              </div>
            ) : aiResult ? (
              // 已提交结果，显示审核结果
              <div className="ai-result">
                <div className={`result-status ${aiResult.is_violation ? 'violation' : 'safe'}`}>
                  {aiResult.is_violation ? (
                    <>
                      <span className="status-icon">⚠️</span>
                      <div className="status-info">
                        <span className="status-text">内容违规</span>
                        <span className="confidence">置信度: {aiResult.confidence}</span>
                      </div>
                    </>
                  ) : (
                    <>
                      <span className="status-icon">✅</span>
                      <div className="status-info">
                        <span className="status-text">内容合规</span>
                        <span className="confidence">置信度: {aiResult.confidence}</span>
                      </div>
                    </>
                  )}
                </div>

                {aiResult.is_violation && aiResult.violation_type && (
                  <div className="violation-details">
                    <span
                      className="violation-type"
                      style={{ backgroundColor: getViolationTypeColor(aiResult.violation_type) }}
                    >
                      {aiResult.violation_type}
                    </span>
                    <div className="analysis-details">
                      <p><strong>审核结果：</strong>该内容被判定为违规，类型：{aiResult.violation_type}</p>
                    </div>
                  </div>
                )}

                {!aiResult.is_violation && (
                  <div className="safe-details">
                    <p><strong>审核结果：</strong>该内容符合社区规范，未发现违规信息。</p>
                  </div>
                )}
              </div>
            ) : (
              <div className="no-ai-result">
                <p>审核结果不可用</p>
              </div>
            )}
          </div>

          <div className="challenge-section">
            <h3>⚔️ 争议处理</h3>
            {relatedChallenge ? (
              <div className="challenge-info">
                <div className="challenge-status">
                  <span className="challenge-icon">⚠️</span>
                  <span>该留言目前存在争议</span>
                </div>
                <div className="challenge-details">
                  <p><strong>挑战ID：</strong>#{relatedChallenge.id}</p>
                  <p><strong>挑战者：</strong>{relatedChallenge.challenger.slice(0, 6)}...{relatedChallenge.challenger.slice(-4)}</p>
                  <p><strong>当前状态：</strong>
                    {relatedChallenge.status === 0 ? '待投票' :
                     relatedChallenge.status === 1 ? '投票中' : '已结算'}
                  </p>
                </div>
              </div>
            ) : post.status === 1 ? (
              <div className="challenge-options">
                <p>如果您认为审核结果有误，可以发起挑战：</p>
                <ManualJudgment 
                  onJudgmentChange={setJudgment}
                  initialJudgment={judgment}
                />
                <button
                  className="challenge-btn"
                  onClick={handleCreateChallenge}
                  disabled={!judgment}
                  style={{
                    marginTop: '15px',
                    opacity: !judgment ? 0.6 : 1,
                    cursor: !judgment ? 'not-allowed' : 'pointer'
                  }}
                >
                  🤔 发起挑战 (质押 0.1 ETH)
                </button>
                <div className="challenge-note">
                  <small>
                    挑战需要质押 0.1 ETH。如果挑战成功，您将获得奖励；
                    如果挑战失败，质押金将被罚没。
                  </small>
                </div>
              </div>
            ) : (
              <div className="no-challenge">
                <p>该留言暂无法发起挑战</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

const getViolationTypeColor = (type) => {
  const colorMap = {
    '广告': '#ff9800',
    '垃圾信息': '#795548',
    '仇恨言论': '#f44336',
    '暴力内容': '#d32f2f',
    '成人内容': '#e91e63',
    '其他违规': '#607d8b'
  };
  return colorMap[type] || '#607d8b';
};

export default PostDetail;